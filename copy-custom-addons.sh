#!/bin/bash

# Script copy 3 custom addons từ Mac sang server qua Tailscale
# 3 folders: biz_client_hsevn, biz_client_hsevn_access, biz_client_hsevn_report

MAC_IP="100.122.93.102"
MAC_USER="nguyenhuucuong"
MAC_PATH="/Users/nguyenhuucuong/sgc_app"
SERVER_ADDONS_PATH="/home/sgc/odoo-19-docker-compose/addons"

echo "=========================================="
echo "📦 COPY CUSTOM ADDONS TỪ MAC SANG SERVER"
echo "=========================================="
echo ""
echo "Mac IP: $MAC_IP"
echo "Mac Path: $MAC_PATH"
echo "Server Addons: $SERVER_ADDONS_PATH"
echo ""

# Kiểm tra kết nối
echo "🔍 Kiểm tra kết nối tới Mac..."
if ! ping -c 2 $MAC_IP &> /dev/null; then
    echo "❌ Không thể kết nối tới Mac qua Tailscale!"
    echo "   Hãy kiểm tra:"
    echo "   1. Tailscale đang chạy trên cả 2 máy"
    echo "   2. IP Mac có đúng không: $MAC_IP"
    exit 1
fi
echo "✅ Kết nối thành công!"
echo ""

# Copy 3 folders
FOLDERS=("biz_client_hsevn" "biz_client_hsevn_access" "biz_client_hsevn_report")

for folder in "${FOLDERS[@]}"; do
    echo "📂 Copy $folder..."
    
    # Xóa folder cũ nếu có
    if [ -d "$SERVER_ADDONS_PATH/$folder" ]; then
        echo "   ⚠️  Folder đã tồn tại, xóa folder cũ..."
        rm -rf "$SERVER_ADDONS_PATH/$folder"
    fi
    
    # Copy folder từ Mac sang (auto accept SSH key)
    scp -o StrictHostKeyChecking=no -r "${MAC_USER}@${MAC_IP}:${MAC_PATH}/${folder}" "$SERVER_ADDONS_PATH/"
    
    if [ $? -eq 0 ]; then
        echo "   ✅ Đã copy $folder thành công!"
    else
        echo "   ❌ Lỗi copy $folder"
        exit 1
    fi
    echo ""
done

# Set permissions
echo "🔧 Thiết lập quyền truy cập..."
chmod -R 755 "$SERVER_ADDONS_PATH"

echo ""
echo "=========================================="
echo "✅ HOÀN TẤT COPY CUSTOM ADDONS"
echo "=========================================="
echo ""
echo "📋 Danh sách addons đã copy:"
ls -lh "$SERVER_ADDONS_PATH" | grep biz_client
echo ""
echo "🔄 Để áp dụng, restart Odoo container:"
echo "   cd /home/sgc/odoo-19-docker-compose"
echo "   docker-compose restart odoo19"
echo ""
echo "📱 Sau đó vào Odoo → Apps → Update Apps List"
echo "   để cài đặt các module mới"
echo ""
