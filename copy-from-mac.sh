#!/bin/bash

# SCRIPT NÀY CHẠY TRÊN MAC
# Copy 3 custom addons từ Mac sang Server

echo "=========================================="
echo "📦 COPY CUSTOM ADDONS → SERVER"
echo "=========================================="
echo ""
echo "⚠️  Chạy script này TRÊN MAC Terminal"
echo ""

# Cấu hình
MAC_PATH="/Users/nguyenhuucuong/sgc_app"
SERVER_IP="100.76.26.63"
SERVER_USER="sgc"
SERVER_PATH="/home/sgc/odoo-19-docker-compose/addons"

FOLDERS=("biz_client_hsevn" "biz_client_hsevn_access" "biz_client_hsevn_report")

# Kiểm tra đường dẫn trên Mac
if [ ! -d "$MAC_PATH" ]; then
    echo "❌ Không tìm thấy thư mục: $MAC_PATH"
    echo "Hãy sửa đường dẫn trong script!"
    exit 1
fi

cd "$MAC_PATH" || exit 1

echo "📂 Thư mục nguồn: $MAC_PATH"
echo "🎯 Server: ${SERVER_USER}@${SERVER_IP}:${SERVER_PATH}"
echo ""

# Copy từng folder
for folder in "${FOLDERS[@]}"; do
    if [ ! -d "$folder" ]; then
        echo "⚠️  Không tìm thấy: $folder"
        continue
    fi
    
    echo "📤 Copy $folder..."
    scp -r "$folder" "${SERVER_USER}@${SERVER_IP}:${SERVER_PATH}/"
    
    if [ $? -eq 0 ]; then
        echo "✅ Đã copy $folder"
    else
        echo "❌ Lỗi copy $folder"
    fi
    echo ""
done

echo "=========================================="
echo "✅ HOÀN TẤT!"
echo "=========================================="
echo ""
echo "🔄 Tiếp theo trên Server:"
echo "   cd /home/sgc/odoo-19-docker-compose"
echo "   docker-compose restart odoo19"
echo ""
