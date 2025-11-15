#!/usr/bin/env bash
set -euo pipefail

# Snapshot script for odoo-19-docker-compose
# - Dumps PostgreSQL DB (using db service credentials from docker-compose)
# - Archives addons/, etc/, filestore/ (if exist)
# - Saves docker-compose config and images list
# - Produces a single tar.gz snapshot and rotates to keep last 7

WORKDIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BACKUP_DIR="$WORKDIR/backups"
TS=$(date +%Y%m%d_%H%M%S)
OUTDIR="$BACKUP_DIR/snapshot_${TS}"
SNAP_TGZ="$BACKUP_DIR/snapshot_${TS}.tar.gz"
LOGFILE="$BACKUP_DIR/backup_${TS}.log"

mkdir -p "$OUTDIR"
mkdir -p "$BACKUP_DIR"

echo "[$(date -Iseconds)] Starting snapshot: $TS" | tee -a "$LOGFILE"

# 1) Dump PostgreSQL using pg_dump from the db service
DB_DUMP_FILE="$OUTDIR/postgres_postgres_${TS}.dump"
if docker compose -f "$WORKDIR/docker-compose.yml" ps db >/dev/null 2>&1; then
  echo "Dumping database to $DB_DUMP_FILE" | tee -a "$LOGFILE"
  # run pg_dump inside db container and stream out
  docker compose -f "$WORKDIR/docker-compose.yml" exec -T db pg_dump -U odoo -d postgres -F c -b -v > "$DB_DUMP_FILE" 2>>"$LOGFILE" || {
    echo "pg_dump failed" | tee -a "$LOGFILE"
    rm -rf "$OUTDIR"
    exit 2
  }
else
  echo "DB service not running or not found. Skipping DB dump." | tee -a "$LOGFILE"
fi

# 2) Archive code and configs (addons, etc, filestore if present)
ARCHIVE_PARTS=()
for path in addons etc filestore enterprise; do
  if [ -e "$WORKDIR/$path" ]; then
    ARCHIVE_PARTS+=("$path")
  fi
done

if [ ${#ARCHIVE_PARTS[@]} -gt 0 ]; then
  TAR_FILE="$OUTDIR/code_${TS}.tar.gz"
  echo "Archiving: ${ARCHIVE_PARTS[*]} -> $TAR_FILE" | tee -a "$LOGFILE"
  # Create tar from WORKDIR containing only listed dirs
  (cd "$WORKDIR" && tar -czf "$TAR_FILE" "${ARCHIVE_PARTS[@]}") 2>>"$LOGFILE" || echo "tar of code failed" | tee -a "$LOGFILE"
else
  echo "No code directories to archive." | tee -a "$LOGFILE"
fi

# 3) Save docker-compose config and images
echo "Saving docker-compose config and images" | tee -a "$LOGFILE"
docker compose -f "$WORKDIR/docker-compose.yml" config > "$OUTDIR/docker-compose-config.yml" 2>>"$LOGFILE" || true
docker compose -f "$WORKDIR/docker-compose.yml" images > "$OUTDIR/docker-images.txt" 2>>"$LOGFILE" || true

# 4) Create final snapshot archive
echo "Creating final snapshot $SNAP_TGZ" | tee -a "$LOGFILE"
( cd "$OUTDIR" && tar -czf "$SNAP_TGZ" . ) 2>>"$LOGFILE" || {
  echo "Failed creating final snapshot archive" | tee -a "$LOGFILE"
  rm -rf "$OUTDIR"
  exit 3
}

# Cleanup temporary outdir
rm -rf "$OUTDIR"

# 5) Rotation: keep last 7 snapshots
echo "Rotating snapshots: keeping last 7" | tee -a "$LOGFILE"
# find snapshot_*.tar.gz sorted by mtime desc, remove older than 7
cd "$BACKUP_DIR"
ls -1t snapshot_*.tar.gz 2>/dev/null | tail -n +8 | xargs -r rm -f

echo "[$(date -Iseconds)] Snapshot completed: $SNAP_TGZ" | tee -a "$LOGFILE"

# Exit success
exit 0
