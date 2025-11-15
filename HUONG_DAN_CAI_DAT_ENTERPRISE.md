# HƯỚNG DẪN CÀI ĐẶT ODOO 19 ENTERPRISE

## 🎯 CHUẨN BỊ

Bạn cần có:
1. ✅ File `odoo_19.0.latest.zip` hoặc `odoo_19.0+e.YYYYMMDD.zip` (Enterprise)
2. ✅ Subscription code (mã kích hoạt) từ Odoo.com

## 📥 BƯỚC 1: TÌM VÀ TẢI FILE ENTERPRISE

### Cách 1: Tải từ Odoo.com (Khuyến nghị)

1. Đăng nhập vào tài khoản Odoo.com của bạn:
   - Truy cập: https://www.odoo.com/my/home
   - Đăng nhập bằng tài khoản đã mua Enterprise

2. Vào mục "My Databases" hoặc "Downloads":
   - Chọn phiên bản: **Odoo 19.0**
   - Chọn edition: **Enterprise**
   - Nhấn **Download** để tải file ZIP

3. File tải về sẽ có dạng:
   ```
   odoo_19.0+e.20250109.zip
   hoặc
   odoo_19.0.latest.zip
   ```

### Cách 2: Tải từ GitHub (Nếu có quyền truy cập)

Nếu bạn có quyền truy cập GitHub Enterprise:
```bash
git clone https://github.com/odoo/enterprise.git --branch 19.0 --depth 1
cd enterprise
zip -r odoo-19-enterprise.zip .
```

### Cách 3: Từ email xác nhận mua hàng

Kiểm tra email xác nhận từ Odoo, thường có link tải trực tiếp.

---

## 📂 BƯỚC 2: GIẢI NÉN VÀ CÀI ĐẶT

### 2.1. Di chuyển file ZIP vào thư mục dự án

```bash
# Giả sử bạn đã tải file về ~/Downloads
cd ~/Downloads

# Di chuyển vào thư mục project
mv odoo_19.0*.zip /home/sgc/odoo-19-docker-compose/
```

### 2.2. Giải nén Enterprise modules

```bash
cd /home/sgc/odoo-19-docker-compose

# Tạo thư mục enterprise nếu chưa có
mkdir -p enterprise

# Giải nén vào thư mục enterprise
unzip -q odoo_19.0*.zip -d enterprise/

# Hoặc nếu file ZIP chứa thư mục odoo
unzip -q odoo_19.0*.zip
mv odoo/addons/* enterprise/  # Nếu cần
```

### 2.3. Kiểm tra cấu trúc thư mục

Sau khi giải nén, cấu trúc phải như sau:
```
/home/sgc/odoo-19-docker-compose/
├── enterprise/
│   ├── account_accountant/
│   ├── account_reports/
│   ├── documents/
│   ├── helpdesk/
│   ├── hr_payroll/
│   ├── mrp_plm/
│   ├── quality_control/
│   ├── sale_subscription/
│   ├── social/
│   ├── studio/
│   └── ... (nhiều module Enterprise khác)
├── addons/
├── etc/
├── docker-compose.yml
└── ...
```

---

## ⚙️ BƯỚC 3: CẤU HÌNH DOCKER-COMPOSE

### 3.1. Cập nhật docker-compose.yml

Mở file `docker-compose.yml` và thêm volume mount cho Enterprise:

```yaml
services:
  odoo19:
    image: odoo:19.0
    depends_on:
      - db
    ports:
      - "10019:8069"
      - "20019:8072"
    volumes:
      - ./addons:/mnt/extra-addons
      - ./enterprise:/mnt/enterprise-addons    # <-- THÊM DÒNG NÀY
      - ./etc:/etc/odoo
      - odoo-data:/var/lib/odoo
    restart: always
    user: root
    entrypoint: /entrypoint.sh
    environment:
      - PIP_BREAK_SYSTEM_PACKAGES=1
```

### 3.2. Cập nhật odoo.conf

Mở file `etc/odoo.conf` và cập nhật `addons_path`:

```ini
[options]
addons_path = /mnt/extra-addons,/mnt/enterprise-addons,/usr/lib/python3/dist-packages/odoo/addons
admin_passwd = minhng.info
db_host = db
db_port = 5432
db_user = odoo
db_password = odoo19@2025
```

**Lưu ý:** Enterprise addons phải đứng TRƯỚC community addons!

---

## 🔄 BƯỚC 4: KHỞI ĐỘNG LẠI CONTAINER

```bash
cd /home/sgc/odoo-19-docker-compose

# Dừng container hiện tại
docker-compose down

# Xóa cache (tùy chọn, nhưng khuyến nghị)
docker-compose rm -f

# Khởi động lại
docker-compose up -d

# Xem log để kiểm tra
docker-compose logs -f odoo19
```

---

## 🔑 BƯỚC 5: KÍCH HOẠT ENTERPRISE

### 5.1. Đăng nhập Odoo

1. Truy cập: http://localhost:10019
2. Đăng nhập bằng tài khoản admin

### 5.2. Nhập Subscription Code

**Cách 1: Qua giao diện web**

1. Vào: **Settings** (Cài đặt)
2. Chọn: **Activate the Enterprise Edition**
3. Nhập **Subscription Code** (mã nhận được từ Odoo.com)
4. Nhấn **Activate**

**Cách 2: Qua API (nếu cần tự động)**

```python
import xmlrpc.client

url = "http://localhost:10019"
db = "odoo19"
username = "admin"
password = "admin"

common = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/common')
uid = common.authenticate(db, username, password, {})

models = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/object')

# Nhập subscription code
models.execute_kw(db, uid, password, 'ir.config_parameter', 'set_param', 
                  ['database.enterprise_code', 'YOUR-SUBSCRIPTION-CODE'])
```

### 5.3. Kiểm tra kích hoạt

Sau khi nhập mã:
- Vào **Apps** → Tìm "Enterprise"
- Bạn sẽ thấy các module Enterprise có sẵn:
  - 📊 Accounting & Finance (account_accountant)
  - 📄 Documents
  - 🎫 Helpdesk
  - 💰 HR Payroll
  - 🏭 PLM (Product Lifecycle Management)
  - 📈 Studio
  - 📱 Social Marketing
  - 💳 Subscriptions
  - ✅ Quality Control
  - ... và nhiều module khác

---

## 🔍 BƯỚC 6: XÁC MINH CÀI ĐẶT

### Kiểm tra Enterprise modules có sẵn

```bash
# Exec vào container
docker-compose exec odoo19 bash

# Kiểm tra đường dẫn addons
ls -la /mnt/enterprise-addons

# Nên thấy các module như:
# account_accountant, documents, helpdesk, hr_payroll, studio, v.v.

# Thoát container
exit
```

### Kiểm tra trong Odoo

1. Vào **Apps** (Ứng dụng)
2. Xóa filter "Apps"
3. Tìm kiếm "Enterprise" hoặc các module như:
   - **Accounting** (account_accountant)
   - **Documents**
   - **Studio**
   - **Helpdesk**

4. Các module này sẽ có icon 💎 hoặc badge "Enterprise"

---

## ❗ XỬ LÝ LỖI THƯỜNG GẶP

### Lỗi 1: Không thấy Enterprise modules

**Nguyên nhân:** Đường dẫn `addons_path` chưa đúng

**Giải pháp:**
```bash
# Kiểm tra trong container
docker-compose exec odoo19 ls -la /mnt/enterprise-addons

# Nếu không có, kiểm tra volume mount trong docker-compose.yml
# Đảm bảo folder ./enterprise có đúng modules
```

### Lỗi 2: Module không cài được

**Nguyên nhân:** Thiếu dependencies

**Giải pháp:**
```bash
# Thêm dependencies vào etc/requirements.txt
echo "python-stdnum" >> etc/requirements.txt
echo "phonenumbers" >> etc/requirements.txt

# Restart container
docker-compose restart odoo19
```

### Lỗi 3: "Invalid subscription code"

**Nguyên nhân:** Mã đã hết hạn hoặc đã dùng cho database khác

**Giải pháp:**
1. Liên hệ Odoo support
2. Hoặc vào Odoo.com → My Account → Databases để gán lại mã

### Lỗi 4: "This database is not registered"

**Nguyên nhân:** Database chưa được kích hoạt

**Giải pháp:**
```sql
-- Vào PostgreSQL
docker-compose exec db psql -U odoo -d odoo19

-- Kiểm tra enterprise code
SELECT * FROM ir_config_parameter WHERE key = 'database.enterprise_code';

-- Nếu trống, cần nhập lại subscription code qua web UI
```

---

## 📋 CHECKLIST HOÀN THÀNH

- [ ] Đã tải file `odoo_19.0*.zip` từ Odoo.com
- [ ] Đã giải nén vào thư mục `enterprise/`
- [ ] Đã cập nhật `docker-compose.yml` với volume mount
- [ ] Đã cập nhật `addons_path` trong `etc/odoo.conf`
- [ ] Đã restart container: `docker-compose restart`
- [ ] Đã nhập Subscription Code trong Settings
- [ ] Đã verify các Enterprise modules hiển thị trong Apps
- [ ] Đã test cài đặt một Enterprise module (vd: Documents)

---

## 🆘 HỖ TRỢ

Nếu gặp vấn đề:

1. **Kiểm tra logs:**
   ```bash
   docker-compose logs -f odoo19
   ```

2. **Kiểm tra addons path:**
   ```bash
   docker-compose exec odoo19 python3 -c "import odoo; print(odoo.tools.config['addons_path'])"
   ```

3. **Liên hệ Odoo support:**
   - Email: support@odoo.com
   - Portal: https://www.odoo.com/help

---

## 📚 TÀI LIỆU THAM KHẢO

- Odoo Documentation: https://www.odoo.com/documentation/19.0/
- Enterprise Installation: https://www.odoo.com/documentation/19.0/administration/install.html
- My Account Portal: https://www.odoo.com/my/home

---

**Cập nhật:** November 9, 2025
**Phiên bản:** Odoo 19.0 Enterprise
**Docker setup:** odoo-19-docker-compose
