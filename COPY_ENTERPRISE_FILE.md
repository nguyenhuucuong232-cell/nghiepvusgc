# HƯỚNG DẪN COPY FILE ODOO ENTERPRISE

## 🎯 MỤC TIÊU
Copy file Odoo 19 Enterprise (.tar.gz) từ máy cá nhân về server: `/home/sgc/odoo-19-docker-compose/`

---

## 📋 CÁC PHƯƠNG PHÁP COPY

### 🔹 PHƯƠNG PHÁP 1: SCP (SSH Copy) - Khuyến nghị
```bash
# Từ máy cá nhân, chạy lệnh:
scp /đường/dẫn/đến/file/odoo-enterprise-19.0.tar.gz sgc@IP_SERVER:/home/sgc/odoo-19-docker-compose/

# Ví dụ:
scp ~/Downloads/odoo-19.0+e.20241109.tar.gz sgc@192.168.1.100:/home/sgc/odoo-19-docker-compose/
```

### 🔹 PHƯƠNG PHÁP 2: RSYNC
```bash
# Từ máy cá nhân:
rsync -avz /đường/dẫn/đến/file/odoo-enterprise-19.0.tar.gz sgc@IP_SERVER:/home/sgc/odoo-19-docker-compose/

# Ví dụ:
rsync -avz ~/Downloads/odoo-19.0+e.20241109.tar.gz sgc@192.168.1.100:/home/sgc/odoo-19-docker-compose/
```

### 🔹 PHƯƠNG PHÁP 3: SFTP
```bash
# Từ máy cá nhân:
sftp sgc@IP_SERVER
cd /home/sgc/odoo-19-docker-compose/
put /đường/dẫn/đến/file/odoo-enterprise-19.0.tar.gz
quit
```

### 🔹 PHƯƠNG PHÁP 4: WinSCP / FileZilla (GUI)
- Mở WinSCP hoặc FileZilla
- Kết nối đến server: `sgc@IP_SERVER:22`
- Navigate đến: `/home/sgc/odoo-19-docker-compose/`
- Drag & drop file Enterprise

### 🔹 PHƯƠNG PHÁP 5: VS Code với SSH Extension
- Ctrl+Shift+P → "Remote-SSH: Connect to Host"
- Chọn server của bạn
- Mở thư mục: `/home/sgc/odoo-19-docker-compose/`
- Drag file từ máy local vào VS Code

---

## 🔍 THÔNG TIN FILE CẦN COPY

**Tên file thường gặp:**
- `odoo-19.0+e.20241109.tar.gz`
- `odoo_19.0+e.latest.tar.gz`
- `odoo-enterprise-19.0.tar.gz`

**Dung lượng:** Khoảng 50-100MB

**Vị trí thường gặp trên máy cá nhân:**
- Windows: `C:\Users\[TenUser]\Downloads\`
- Mac: `/Users/[TenUser]/Downloads/`
- Linux: `/home/[TenUser]/Downloads/`

---

## ⚡ SAU KHI COPY XONG

1. **Kiểm tra file đã copy thành công:**
```bash
cd /home/sgc/odoo-19-docker-compose/
ls -lh *.gz
```

2. **Giải nén và cài đặt tự động:**
```bash
./install-enterprise.sh
```

3. **Hoặc giải nén thủ công:**
```bash
tar -xzf odoo-19.0+e.*.tar.gz
mv odoo-19.0+e.*/* enterprise/
rmdir odoo-19.0+e.*
```

---

## 🛠️ XỬ LÝ LỖI THƯỜNG GẶP

### ❌ Lỗi Permission Denied
```bash
# Trên server, cấp quyền:
sudo chmod 755 /home/sgc/odoo-19-docker-compose/
```

### ❌ Lỗi SSH Connection
```bash
# Kiểm tra SSH service:
sudo systemctl status ssh

# Khởi động SSH nếu cần:
sudo systemctl start ssh
```

### ❌ Lỗi File Too Large
```bash
# Kiểm tra dung lượng còn trống:
df -h /home/sgc/
```

---

## 📞 SUPPORT

Nếu gặp khó khăn, hãy cho tôi biết:
1. **Hệ điều hành máy cá nhân:** Windows/Mac/Linux
2. **IP của server:** (để tạo lệnh chính xác)
3. **Tên file Enterprise:** (để verify)
4. **Thông báo lỗi:** (nếu có)

---

**📌 LƯU Ý:** 
- Thay `IP_SERVER` bằng IP thực của server
- Thay `/đường/dẫn/đến/file/` bằng đường dẫn thực trên máy bạn
- Đảm bảo kết nối SSH hoạt động trước khi copy