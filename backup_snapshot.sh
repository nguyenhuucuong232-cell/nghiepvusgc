#!/bin/bash
# Simple backup script for Odoo 19 snapshot

set -e

echo "=============================================="
echo "ODOO 19 SNAPSHOT BACKUP"
echo "=============================================="

BACKUP_DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_DIR="/home/sgc/odoo-backups"
BACKUP_NAME="odoo19_snapshot_${BACKUP_DATE}"
BACKUP_PATH="${BACKUP_DIR}/${BACKUP_NAME}"

echo "📁 Creating backup directory..."
mkdir -p "$BACKUP_PATH"

echo "🗄️  Backing up database odoo19..."
docker compose -f /home/sgc/odoo-19-docker-compose/docker-compose.yml exec -T db pg_dump -U odoo odoo19 > "${BACKUP_PATH}/odoo19_database.sql"
echo "   ✓ Database backed up"

echo "📎 Backing up filestore..."
if [ -d "/home/sgc/odoo-19-docker-compose/etc/filestore/odoo19" ]; then
    cp -r /home/sgc/odoo-19-docker-compose/etc/filestore "${BACKUP_PATH}/"
    echo "   ✓ Filestore backed up"
fi

echo "⚙️  Backing up configs..."
cp /home/sgc/odoo-19-docker-compose/docker-compose.yml "${BACKUP_PATH}/"
cp /home/sgc/odoo-19-docker-compose/entrypoint.sh "${BACKUP_PATH}/"
mkdir -p "${BACKUP_PATH}/etc"
cp /home/sgc/odoo-19-docker-compose/etc/odoo.conf "${BACKUP_PATH}/etc/"
cp /home/sgc/odoo-19-docker-compose/etc/requirements.txt "${BACKUP_PATH}/etc/"
echo "   ✓ Configs backed up"

echo "🗜️  Compressing backup..."
cd "$BACKUP_DIR"
tar -czf "${BACKUP_NAME}.tar.gz" "$BACKUP_NAME"
echo "   ✓ Backup compressed: ${BACKUP_NAME}.tar.gz"

rm -rf "$BACKUP_NAME"

echo "🔗 Creating latest links..."
ln -sf "${BACKUP_NAME}.tar.gz" "odoo19_latest_snapshot.tar.gz"

echo ""
echo "=============================================="
echo "✅ SNAPSHOT BACKUP COMPLETED!"
echo "=============================================="
echo "📁 Location: ${BACKUP_DIR}/${BACKUP_NAME}.tar.gz"
echo "🔗 Latest: ${BACKUP_DIR}/odoo19_latest_snapshot.tar.gz"
