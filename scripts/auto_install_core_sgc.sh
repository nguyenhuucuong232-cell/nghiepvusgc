#!/usr/bin/env bash
# Auto-install core_sgc in the running docker-compose odoo19 service.
# Behavior:
# 1. Start a background log tail to logs/odoo_install.log
# 2. Run docker-compose exec to call odoo CLI to install the module
# 3. Wait for completion, then print last lines of logs and query DB for module state

set -eu
ROOT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT_DIR"
mkdir -p logs
LOGFILE="logs/odoo_install.log"
# Start background tail of docker-compose logs for odoo19
# Use --no-color to keep logs plain
echo "Starting background log tail to $LOGFILE"
# Pick a compose command: prefer 'docker compose', then 'docker-compose'
COMPOSE_CMD=""
if command -v docker >/dev/null 2>&1 && docker compose version >/dev/null 2>&1; then
  COMPOSE_CMD="docker compose"
elif command -v docker-compose >/dev/null 2>&1; then
  COMPOSE_CMD="docker-compose"
fi

if [ -n "$COMPOSE_CMD" ]; then
  # shellcheck disable=SC2086
  $COMPOSE_CMD logs -f --no-color odoo19 > "$LOGFILE" 2>&1 &
  TAIL_PID=$!
else
  echo "Warning: neither 'docker compose' nor 'docker-compose' found in PATH."
  echo "Logs will be written to $LOGFILE but container commands cannot be run from this host."
  echo "If you have docker available, re-run this script where docker/docker-compose is installed."
  # start a placeholder empty log file
  : > "$LOGFILE"
  TAIL_PID=""
fi
# Give logs a moment to start
sleep 1

echo "Running installer inside odoo19 (may take a few minutes)..."
# Run the Odoo binary inside the container to force-install the module
# Use -T to disable pseudo-tty allocation (safer for CI)
# If this step is interrupted in this environment, the script will still capture logs
set +e
EXIT_CODE=127
if [ -n "$COMPOSE_CMD" ]; then
  echo "Running installer inside odoo19 via: $COMPOSE_CMD exec -T odoo19 ..."
  # shellcheck disable=SC2086
  $COMPOSE_CMD exec -T odoo19 odoo -c /etc/odoo/odoo.conf -i core_sgc --stop-after-init
  EXIT_CODE=$?
else
  echo "Cannot run container CLI: no docker-compose or docker compose."
  echo "As a fallback you can run the XML-RPC installer script: scripts/install_core_sgc_xmlrpc.py"
fi
set -e

# Give logs a brief moment to flush
sleep 2
# Stop background tail
if [ -n "$TAIL_PID" ]; then
  kill "$TAIL_PID" 2>/dev/null || true
  wait "$TAIL_PID" 2>/dev/null || true
fi

echo "Installer finished with exit code: $EXIT_CODE"

# Show the last 400 lines of the log (or the whole file if smaller)
echo "--- Last lines of $LOGFILE ---"
tail -n 400 "$LOGFILE" || true

echo "Querying DB for core_sgc module state..."
docker-compose exec -T db psql -U odoo -d postgres -c "SELECT name, state FROM ir_module_module WHERE name='core_sgc';"
# Query the Postgres DB for module state
echo "Querying DB for core_sgc module state..."
if [ -n "$COMPOSE_CMD" ]; then
  # shellcheck disable=SC2086
  $COMPOSE_CMD exec -T db psql -U odoo -d postgres -c "SELECT name, state FROM ir_module_module WHERE name='core_sgc';"
else
  echo "Cannot run DB query because docker compose is not available on this host."
  echo "You can check module state by running on the host where docker-compose is available:"
  echo "  docker compose exec -T db psql -U odoo -d postgres -c \"SELECT name, state FROM ir_module_module WHERE name='core_sgc';\""
  echo "Or use the XML-RPC fallback script to poll installation:"
  echo "  ODOO_HOST=localhost ODOO_PORT=10019 ODOO_DB=postgres ODOO_USER=admin ODOO_PASS=yourpassword python3 scripts/install_core_sgc_xmlrpc.py"
fi

if [ "$EXIT_CODE" -eq 0 ]; then
  echo "Installer command finished successfully (exit 0). Check log above for any ParseError/Traceback entries."
else
  echo "Installer command returned non-zero exit. Inspect the logs above for ParseError or Traceback messages."
fi

echo "If you want me to auto-patch a reported ParseError, paste the traceback here or let me tail the log live and I'll attempt a minimal fix." 
