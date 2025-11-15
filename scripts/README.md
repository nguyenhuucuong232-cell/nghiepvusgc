# Hướng dẫn sử dụng Scripts

## 1. Tạo 10 công ty Việt Nam vào Odoo

### Yêu cầu:
- Odoo đã được khởi động và chạy tại `http://localhost:10019`
- Đã tạo database và có tài khoản admin

### Các bước thực hiện:

#### Bước 1: Tạo database Odoo (nếu chưa có)
1. Truy cập: http://localhost:10019
2. Nhập thông tin tạo database:
   - **Database Name**: `odoo19_db` (hoặc tên bạn muốn)
   - **Email**: email admin của bạn
   - **Password**: mật khẩu admin
   - **Master Password**: `minhng.info`
3. Nhấn "Create Database"

#### Bước 2: Chạy script tạo công ty
```bash
cd /home/sgc/odoo-19-docker-compose
python3 scripts/create_companies.py
```

Script sẽ hỏi:
- Database name: nhập tên database bạn vừa tạo (ví dụ: `odoo19_db`)
- Admin email: nhập email admin
- Admin password: nhập mật khẩu admin

Script sẽ tạo 10 công ty Việt Nam với thông tin thật:
1. ✅ Công ty TNHH Công Nghệ FPT
2. ✅ Công ty Cổ phần Viettel
3. ✅ Công ty Cổ phần Vinamilk
4. ✅ Ngân hàng TMCP Vietcombank
5. ✅ Tập đoàn Hòa Phát
6. ✅ Công ty Cổ phần Thế Giới Di Động
7. ✅ Tập đoàn Masan
8. ✅ Công ty Cổ phần Dược phẩm Hậu Giang
9. ✅ Công ty Cổ phần Sacombank
10. ✅ Công ty TNHH VNG Corporation

---

## 2. Backup tự động

### ✅ Đã cài đặt xong!

Hệ thống backup tự động đã được thiết lập với các thông số:

- ⏰ **Thời gian chạy**: 4:00 sáng mỗi ngày (giờ Việt Nam)
- 📁 **Vị trí lưu backup**: `/home/sgc/odoo-19-docker-compose/backups/`
- 🗓️ **Thời gian lưu trữ**: 7 ngày (tự động xóa backup cũ hơn 7 ngày)
- 📝 **Log file**: `/home/sgc/odoo-19-docker-compose/backups/backup.log`

### Backup bao gồm:
- ✅ Tất cả databases PostgreSQL của Odoo
- ✅ Odoo filestore (attachments, images)
- ✅ Tự động nén file (.gz) để tiết kiệm dung lượng

### Kiểm tra backup:

**Xem cron job:**
```bash
crontab -l
```

**Chạy backup thủ công ngay lập tức:**
```bash
/home/sgc/odoo-19-docker-compose/scripts/backup_odoo.sh
```

**Xem log backup:**
```bash
cat /home/sgc/odoo-19-docker-compose/backups/backup.log
```

**Xem danh sách backup:**
```bash
ls -lh /home/sgc/odoo-19-docker-compose/backups/
```

### Restore backup:

**Restore database từ backup:**
```bash
# Giải nén file backup
gunzip /home/sgc/odoo-19-docker-compose/backups/odoo19_db_20251108_040000.sql.gz

# Restore vào database mới
docker exec -i odoo-19-docker-compose-db-1 psql -U odoo -d odoo19_db_restored < /home/sgc/odoo-19-docker-compose/backups/odoo19_db_20251108_040000.sql
```

**Restore filestore:**
```bash
tar -xzf /home/sgc/odoo-19-docker-compose/backups/odoo_filestore_20251108_040000.tar.gz -C ./etc/
```

---

## 3. Các lệnh hữu ích

### Quản lý Odoo:
```bash
# Khởi động Odoo
docker compose up -d

# Dừng Odoo
docker compose down

# Restart Odoo
docker compose restart

# Xem logs
docker compose logs -f odoo19

# Xem trạng thái containers
docker compose ps
```

### Quản lý Database:
```bash
# Truy cập PostgreSQL shell
docker exec -it odoo-19-docker-compose-db-1 psql -U odoo

# List tất cả databases
docker exec -it odoo-19-docker-compose-db-1 psql -U odoo -c "\l"

# Backup database thủ công
docker exec odoo-19-docker-compose-db-1 pg_dump -U odoo odoo19_db > backup.sql
```

---

## Troubleshooting

### Lỗi không tạo được công ty:
- Kiểm tra Odoo đã chạy: `docker compose ps`
- Kiểm tra database đã tồn tại
- Kiểm tra thông tin đăng nhập (email/password)

### Backup không chạy tự động:
- Kiểm tra cron job: `crontab -l`
- Kiểm tra log: `cat /home/sgc/odoo-19-docker-compose/backups/backup.log`
- Chạy thủ công để test: `/home/sgc/odoo-19-docker-compose/scripts/backup_odoo.sh`

### Hết dung lượng đĩa:
- Backup tự động xóa file cũ hơn 7 ngày
- Có thể thay đổi `RETENTION_DAYS` trong file `scripts/backup_odoo.sh`
- Xóa backup thủ công: `rm /home/sgc/odoo-19-docker-compose/backups/*.sql.gz`
