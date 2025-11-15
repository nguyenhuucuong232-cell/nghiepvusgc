#!/usr/bin/env bash
# Auto installer + conservative auto-patcher for core_sgc
#
# What it does:
# - Detects `docker compose` or `docker-compose` on the host
# - Stops running odoo19 service
# - Runs a one-off Odoo CLI to install core_sgc and captures logs
# - If installation fails with an XML ParseError referencing a view in
#   /mnt/extra-addons/core_sgc/views/*.xml, it maps that path to the
#   repository (./addons/core_sgc/...) and comments-out a small region
#   around the reported line (conservative disabling) so parsing can proceed.
# - Retries the install up to N attempts.
# - Restarts the normal odoo19 service at the end.
#
# Safety:
# - Makes a backup of the addons folder before modifying files.
# - Writes patch actions to logs/patch_actions.log.

set -eo pipefail

ROOT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT_DIR"
mkdir -p logs backups
LOGFILE="logs/oneoff_install.log"
PATCHLOG="logs/patch_actions.log"
BACKUP_DIR="backups/addons-$(date +%Y%m%dT%H%M%S)"
mkdir -p "$BACKUP_DIR"

MOD_LIST="logs/modified_files.list"
: > "$MOD_LIST"

echo "Backing up addons to $BACKUP_DIR"
cp -a addons "$BACKUP_DIR/" || true

# detect compose command
COMPOSE_CMD=""
if command -v docker >/dev/null 2>&1 && docker compose version >/dev/null 2>&1; then
  COMPOSE_CMD="docker compose"
elif command -v docker-compose >/dev/null 2>&1; then
  COMPOSE_CMD="docker-compose"
else
  echo "Error: neither 'docker compose' nor 'docker-compose' found in PATH." >&2
  exit 1
fi

echo "Using compose command: $COMPOSE_CMD"

# Detect the target Postgres database by checking for the Odoo modules table
TARGET_DB=""
echo "Detecting target Postgres database..." | tee -a "$PATCHLOG"
set +e
db_list=$($COMPOSE_CMD exec -T db psql -U odoo -d postgres -t -c "SELECT datname FROM pg_database WHERE datistemplate = false;" 2>/dev/null | tr -d ' \r')
for db in $db_list; do
  has_table=$($COMPOSE_CMD exec -T db psql -U odoo -d "$db" -t -c "SELECT 1 FROM pg_tables WHERE tablename='ir_module_module' LIMIT 1;" 2>/dev/null | tr -d ' \r')
  if [ "$has_table" = "1" ]; then
    TARGET_DB="$db"
    break
  fi
done
set -e
if [ -z "$TARGET_DB" ]; then
  TARGET_DB="postgres"
fi
echo "Using target DB: $TARGET_DB" | tee -a "$PATCHLOG"

attempt=0
max_attempts=6
patched_any=0

echo "Stopping odoo19 service (Postgres will remain)..."
# ignore errors
set +e
$COMPOSE_CMD stop odoo19 >/dev/null 2>&1
set -e

while [ $attempt -lt $max_attempts ]; do
  attempt=$((attempt+1))
  echo "[attempt $attempt/$max_attempts] Running one-off installer (logs -> $LOGFILE)"
  # ensure addon is present inside container
  addon_present=$($COMPOSE_CMD run --rm --no-deps odoo19 bash -lc "test -d /mnt/extra-addons/core_sgc && echo yes || echo no" 2>/dev/null || echo no)
  if [ "$addon_present" != "yes" ]; then
    echo "Addon /mnt/extra-addons/core_sgc not present inside container. Aborting." | tee -a "$PATCHLOG"
    break
  fi

  # run one-off via bash to ensure binary available; use detected DB
  $COMPOSE_CMD run --rm --no-deps odoo19 bash -lc "odoo -c /etc/odoo/odoo.conf -d $TARGET_DB -i core_sgc --stop-after-init --log-level=debug" 2>&1 | tee "$LOGFILE"

  # check DB module state
  echo "Querying DB for core_sgc state..."
  set +e
  state=$($COMPOSE_CMD exec -T db psql -U odoo -d "$TARGET_DB" -t -c "SELECT state FROM ir_module_module WHERE name='core_sgc'" 2>/dev/null | tr -d ' \n\r')
  set -e
  echo "module state: ${state:-(unknown)}"
  if [ "$state" = "installed" ]; then
    echo "core_sgc installed successfully"
    break
  fi

  # search for ParseError in the captured stdout/stderr log
  parse_line=$(grep -Eo "while parsing [^:]+:[0-9]+" "$LOGFILE" | head -n1 || true)
  if [ -z "$parse_line" ]; then
    echo "No ParseError marker in $LOGFILE; checking /etc/odoo/odoo-server.log inside container..." | tee -a "$PATCHLOG"
    # copy last 800 lines of server log for inspection
    $COMPOSE_CMD run --rm --no-deps odoo19 bash -lc "test -f /etc/odoo/odoo-server.log && tail -n 800 /etc/odoo/odoo-server.log || true" 2>/dev/null > logs/oneoff_server.log || true
    parse_line=$(grep -Eo "while parsing [^:]+:[0-9]+" logs/oneoff_server.log | head -n1 || true)
    if [ -z "$parse_line" ]; then
      echo "No 'while parsing' ParseError found in logs. Will not attempt auto-patch." | tee -a "$PATCHLOG"
      break
    else
      echo "Found ParseError in server log: $parse_line" | tee -a "$PATCHLOG"
    fi
  fi

  echo "Found ParseError marker: $parse_line"
  # extract remote path and line
  # format: while parsing /mnt/extra-addons/core_sgc/views/xxx.xml:15
  remote_path=$(echo "$parse_line" | sed -E 's/while parsing //g' | sed -E 's/:([0-9]+)$//')
  line_no=$(echo "$parse_line" | sed -E 's/.*:([0-9]+)$/\1/')

  echo "remote_path=$remote_path line_no=$line_no"

  # only act on files inside core_sgc
  if [[ "$remote_path" != *"/core_sgc/"* ]]; then
    echo "ParseError not inside core_sgc (path=$remote_path). Stop automatic patching." | tee -a "$PATCHLOG"
    break
  fi

  # map remote to local repo path
  local_path=$(echo "$remote_path" | sed -E 's|/mnt/extra-addons|./addons|')
  # normalize
  local_path="$(realpath --canonicalize-missing "$local_path")"

  if [ ! -f "$local_path" ]; then
    echo "Local file $local_path not found. Stop." | tee -a "$PATCHLOG"
    break
  fi

  echo "Will attempt conservative comment-out around line $line_no in $local_path" | tee -a "$PATCHLOG"

  # compute start/end
  start=$((line_no - 3))
  if [ $start -lt 1 ]; then start=1; fi
  end=$((line_no + 3))

  # backup file
  cp -a "$local_path" "$local_path.bak" || true

  # insert comment markers around the region
  # wrap the offending region inside an XML comment (conservative)
  tmpfile="$local_path.tmp"
  sed -n "1,$((start-1))p" "$local_path" > "$tmpfile"
  printf "%s\n" "<!-- AUTO-PATCH-START -->" >> "$tmpfile"
  sed -n "${start},${end}p" "$local_path" >> "$tmpfile"
  printf "%s\n" "<!-- AUTO-PATCH-END -->" >> "$tmpfile"
  sed -n "$((end+1)),\$p" "$local_path" >> "$tmpfile"
  mv "$tmpfile" "$local_path"

  echo "Patched $local_path (lines $start..$end wrapped in XML comment). Backup at $local_path.bak" | tee -a "$PATCHLOG"
  # record modified file for potential commit
  if ! grep -Fxq "$local_path" "$MOD_LIST" 2>/dev/null; then
    echo "$local_path" >> "$MOD_LIST"
  fi
  patched_any=1

  # small delay before retry
  sleep 1
done

# If we applied automatic patches, try to create a local git branch and commit the changes
if [ $patched_any -eq 1 ]; then
  echo "Preparing git commit for automatic patches..." | tee -a "$PATCHLOG"
  if command -v git >/dev/null 2>&1 && git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
    BRANCH="auto-patch-core_sgc-$(date +%Y%m%dT%H%M%S)"
    echo "Creating branch $BRANCH" | tee -a "$PATCHLOG"
    git switch -c "$BRANCH" >/dev/null 2>&1 || git checkout -b "$BRANCH" >/dev/null 2>&1 || true
    if [ -s "$MOD_LIST" ]; then
      xargs -a "$MOD_LIST" -r git add -- || true
      git commit -m "auto-patch(core_sgc): temporarily comment problematic XML regions to allow installation\n\nFiles auto-patched by scripts/auto_install_and_patch.sh" || true
      echo "Committed patched files to branch $BRANCH. Use: git push -u origin $BRANCH" | tee -a "$PATCHLOG"
    else
      echo "No files recorded to commit." | tee -a "$PATCHLOG"
    fi
  else
    echo "git not available or this is not a git repo; skipped commit." | tee -a "$PATCHLOG"
  fi
fi

echo "Restarting odoo19 service"
$COMPOSE_CMD up -d odoo19

if [ $patched_any -eq 1 ]; then
  echo "One or more automatic patches applied. See $PATCHLOG and backups in $BACKUP_DIR" | tee -a "$PATCHLOG"
else
  echo "No automatic patches applied." | tee -a "$PATCHLOG"
fi

echo "Done. Check logs/oneoff_install.log and logs/patch_actions.log for details."
