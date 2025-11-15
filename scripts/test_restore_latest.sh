#!/usr/bin/env bash
set -euo pipefail

WORKDIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SNAP_DIR="$WORKDIR/backups"

# Find latest snapshot
SNAPSHOT=$(ls -1t "$SNAP_DIR"/snapshot_*.tar.gz 2>/dev/null | head -n1 || true)
if [ -z "$SNAPSHOT" ]; then
  echo "No snapshot found in $SNAP_DIR"
  exit 2
fi

TS=$(date +%Y%m%d_%H%M%S)
TEST_DB="test_restore_${TS}"

echo "Using snapshot: $SNAPSHOT"
echo "Creating temporary test DB: $TEST_DB"

# Create DB
docker compose -f "$WORKDIR/docker-compose.yml" exec -T db psql -U odoo -d postgres -c "DROP DATABASE IF EXISTS \"$TEST_DB\";" || true
docker compose -f "$WORKDIR/docker-compose.yml" exec -T db psql -U odoo -d postgres -c "CREATE DATABASE \"$TEST_DB\";"

# Stream dump from tar into pg_restore
# Find dump member name inside the snapshot archive (supports leading ./)
echo "Locating dump member inside $SNAPSHOT"
DUMP_MEMBER=$(tar -tzf "$SNAPSHOT" | grep -E 'postgres_postgres_.*\.dump$' | head -n1 || true)
if [ -z "$DUMP_MEMBER" ]; then
  echo "No postgres dump found inside $SNAPSHOT" >&2
  exit 3
fi
echo "Found dump member: $DUMP_MEMBER"
echo "Restoring dump into $TEST_DB (this may take a while) ..."
set -o pipefail
tar -Oxzf "$SNAPSHOT" "$DUMP_MEMBER" | docker compose -f "$WORKDIR/docker-compose.yml" exec -T db pg_restore -U odoo -d "$TEST_DB" -v

RC=$?
if [ $RC -ne 0 ]; then
  echo "pg_restore failed with code $RC"
  exit $RC
fi

echo "Restore completed into $TEST_DB"

echo "Running a quick check: count tables in $TEST_DB"
docker compose -f "$WORKDIR/docker-compose.yml" exec -T db psql -U odoo -d "$TEST_DB" -c "SELECT count(*) FROM information_schema.tables WHERE table_schema='public';"

# Optionally drop test DB (keep it for manual inspection). We'll drop it to keep the server clean.
echo "Dropping test DB $TEST_DB"
docker compose -f "$WORKDIR/docker-compose.yml" exec -T db psql -U odoo -d postgres -c "DROP DATABASE IF EXISTS \"$TEST_DB\";"

echo "Test restore finished successfully."
exit 0
