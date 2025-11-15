# 🔐 HƯỚNG DẪN KÍCH HOẠT ODOO 19 ENTERPRISE LICENSE

## 📌 Vấn đề hiện tại
- ✅ Enterprise modules đã được cài đặt (1,378 modules)
- ✅ Cấu hình addons_path đã đúng
- ❌ **Chưa kích hoạt Subscription Code** → Chỉ dùng thử 1 tháng

## 🎯 CÁCH KÍCH HOẠT SUBSCRIPTION

### Phương án 1: Kích hoạt qua giao diện Odoo (Khuyến nghị)

#### Bước 1: Đăng nhập Odoo
```
URL: http://localhost:10019
Database: odoo19
Username: admin
Password: admin
```

#### Bước 2: Vào Settings
1. Click vào **Settings** (⚙️) ở menu trên
2. Hoặc truy cập: `http://localhost:10019/web#action=base.action_res_config_settings`

#### Bước 3: Tìm phần Enterprise Subscription
1. Scroll xuống tìm section **"Odoo Enterprise"** hoặc **"Subscription"**
2. Nếu không thấy, vào **Apps** → Remove filter "Apps" → Search "Enterprise"

#### Bước 4: Nhập Subscription Code
1. Tìm field **"Subscription Code"** hoặc **"Enterprise Code"**
2. Paste code có dạng: `ODOO-ENTERPRISE-XXXXXXXXX`
3. Click **"Activate"** hoặc **"Register"**

#### Bước 5: Xác nhận kích hoạt thành công
- Hệ thống sẽ hiện thông báo: "Subscription activated successfully"
- Thông tin license sẽ hiển thị:
  - Expiration Date
  - Number of users
  - Apps included

---

### Phương án 2: Kích hoạt qua Database Manager

#### Bước 1: Truy cập Database Manager
```
URL: http://localhost:10019/web/database/manager
Password: minhng.info
```

#### Bước 2: Kích hoạt Enterprise
1. Chọn database **odoo19**
2. Click button **"Enterprise"** hoặc **"Register"**
3. Nhập Subscription Code
4. Click **"Submit"**

---

### Phương án 3: Kích hoạt thủ công qua file (Nếu offline)

#### Bước 1: Lưu Subscription Code vào file
```bash
cd /home/sgc/odoo-19-docker-compose
nano subscription_code.txt
```

Paste Subscription Code vào file, save và exit (Ctrl+X → Y → Enter)

#### Bước 2: Exec vào container
```bash
docker compose exec odoo19 bash
```

#### Bước 3: Kích hoạt qua CLI
```bash
odoo-bin -d odoo19 -c /etc/odoo/odoo.conf --load-language=vi_VN --stop-after-init
```

#### Bước 4: Restart container
```bash
docker compose restart odoo19
```

---

## 🔍 LẤY SUBSCRIPTION CODE TỪ ĐÂU?

### Nơi 1: Email xác nhận từ Odoo
- Kiểm tra email đã dùng để mua license
- Tìm email từ: `no-reply@odoo.com` hoặc `sales@odoo.com`
- Subject có dạng: "Odoo Enterprise Subscription" hoặc "Welcome to Odoo"
- Trong email sẽ có link hoặc code để kích hoạt

### Nơi 2: Odoo.com Account
1. Truy cập: https://www.odoo.com/my/home
2. Đăng nhập với tài khoản đã mua license
3. Vào **My Account** → **Subscriptions**
4. Click vào subscription của bạn
5. Copy **Subscription Code**

### Nơi 3: Partner/Đại lý
- Liên hệ với đại lý/partner nơi bạn mua license
- Yêu cầu cung cấp Subscription Code
- Code thường được gửi qua email sau khi thanh toán

### Nơi 4: Odoo Support
Nếu không tìm thấy code:
1. Gửi email: support@odoo.com
2. Cung cấp thông tin:
   - Invoice number (Số hóa đơn)
   - Email đã dùng để mua
   - Company name
   - Contract number (nếu có)

---

## ✅ KIỂM TRA KÍCH HOẠT THÀNH CÔNG

### Cách 1: Kiểm tra trên giao diện
1. Vào **Settings** → Scroll xuống
2. Tìm section **"Odoo Enterprise"**
3. Nếu thấy:
   - ✅ Expiration Date (Ngày hết hạn)
   - ✅ Number of users
   - ✅ Status: Active
   → **Đã kích hoạt thành công!**

### Cách 2: Kiểm tra Enterprise Apps
1. Vào **Apps**
2. Remove filter "Apps"
3. Search các app Enterprise:
   - **Studio** ⭐
   - **Documents** 📄
   - **Helpdesk** 🎫
   - **Sign** ✍️
   - **Planning** 📅
4. Nếu thấy các app này **không có watermark** "Trial" → ✅ Đã kích hoạt

### Cách 3: Kiểm tra Database Manager
```
URL: http://localhost:10019/web/database/manager
Password: minhng.info
```
- Database **odoo19** sẽ có icon **Enterprise** ⭐

### Cách 4: Kiểm tra log
```bash
docker compose logs odoo19 | grep -i "enterprise\|subscription"
```

---

## 🔧 TROUBLESHOOTING

### Vấn đề 1: Không tìm thấy field "Subscription Code"

**Nguyên nhân:**
- Enterprise modules chưa được load đúng
- Settings chưa refresh

**Giải pháp:**
```bash
# Restart container
docker compose restart odoo19

# Hoặc update apps list
# Vào Apps → Click nút "Update Apps List" (3 chấm ở góc trên)
```

### Vấn đề 2: Báo lỗi "Invalid Subscription Code"

**Nguyên nhân:**
- Code sai hoặc đã được sử dụng
- Code đã hết hạn
- Server không có internet để verify

**Giải pháp:**
```bash
# Kiểm tra internet
docker compose exec odoo19 ping -c 3 services.odoo.com

# Nếu không có internet, cấu hình proxy hoặc liên hệ Odoo support
```

### Vấn đề 3: Báo "Already registered"

**Nguyên nhân:**
- Database đã được kích hoạt trước đó với code khác

**Giải pháp:**
1. Vào **Settings** → Tìm **"Deregister Database"**
2. Click **"Unlink"** hoặc **"Deregister"**
3. Nhập lại Subscription Code mới

### Vấn đề 4: Sau khi kích hoạt vẫn hiện "Trial"

**Nguyên nhân:**
- Cache browser
- Session chưa refresh

**Giải pháp:**
```bash
# Restart Odoo
docker compose restart odoo19

# Clear browser cache: Ctrl+F5
# Hoặc logout → login lại
```

---

## 📊 CÁC LOẠI LICENSE ODOO

### 1. **One App Free** (Miễn phí)
- 1 app bất kỳ miễn phí
- Unlimited users
- Không cần Subscription Code

### 2. **Standard** ($24.90/user/month)
- Tất cả apps Standard
- Bao gồm: CRM, Sales, Invoicing, Purchase, Inventory, MRP, etc.
- **Cần Subscription Code**

### 3. **Custom** ($37.40/user/month)
- Tất cả apps Standard + Enterprise
- Bao gồm:
  - Studio ⭐
  - Documents 📄
  - Helpdesk 🎫
  - Sign ✍️
  - Planning 📅
  - Social Marketing 📱
  - Field Service 🔧
  - Quality 🏅
  - IoT 🌐
- **Cần Subscription Code**

### 4. **Enterprise (On-premise)**
- License perpetual hoặc theo năm
- Self-hosted
- **Cần Subscription Code**

---

## 💡 MẸO HAY

### 1. Kiểm tra license còn bao nhiêu user
```
Settings → Users & Companies → Users
```
Xem số lượng active users so với license

### 2. Gia hạn license trước khi hết hạn
- Odoo sẽ gửi email nhắc nhở trước 30 ngày
- Gia hạn tại: https://www.odoo.com/my/home

### 3. Chuyển đổi từ Trial sang Production
```
Settings → Database Management → Backup
```
Backup database trước khi kích hoạt license chính thức

### 4. Sử dụng nhiều database với 1 license
- 1 Subscription Code chỉ dùng cho **1 production database**
- Có thể tạo nhiều test/staging databases (không cần code)
- Test database sẽ có watermark "Demo" hoặc "Test"

---

## 📞 LIÊN HỆ HỖ TRỢ

### Odoo Support
- **Email**: support@odoo.com
- **Website**: https://www.odoo.com/help
- **Documentation**: https://www.odoo.com/documentation/19.0

### Odoo Vietnam Partner
- Tìm partner tại: https://www.odoo.com/partners

### Community
- **Forum**: https://www.odoo.com/forum
- **GitHub**: https://github.com/odoo/odoo/issues

---

## 📝 CHECKLIST KÍCH HOẠT

- [ ] Đã có Subscription Code
- [ ] Đã đăng nhập Odoo (admin/admin)
- [ ] Đã vào Settings
- [ ] Đã tìm thấy field "Subscription Code"
- [ ] Đã nhập code và click "Activate"
- [ ] Đã thấy thông báo "Success"
- [ ] Đã kiểm tra Expiration Date
- [ ] Đã test các Enterprise apps (Studio, Documents, etc.)
- [ ] Đã restart Odoo để chắc chắn: `docker compose restart odoo19`

---

## 🎉 SAU KHI KÍCH HOẠT THÀNH CÔNG

### Bước tiếp theo:

1. **Cài đặt Enterprise Apps cần thiết**
   ```
   Apps → Remove filter → Install:
   - Studio (Tạo custom apps)
   - Documents (Quản lý tài liệu)
   - Helpdesk (Hỗ trợ khách hàng)
   - Sign (Chữ ký điện tử)
   - Planning (Lập kế hoạch)
   ```

2. **Cấu hình multi-company với Enterprise features**
   - Advanced reporting
   - Inter-company transactions
   - Consolidated reports

3. **Setup automated workflows**
   - Studio workflows
   - Approvals
   - Automated actions

4. **Train users**
   - Enterprise features training
   - Best practices
   - Custom workflows

---

**🎯 MỤC TIÊU**: Kích hoạt thành công và sử dụng full Enterprise features!

**⏰ Thời gian**: 5-10 phút

**🔧 Hỗ trợ**: Nếu cần hỗ trợ, gửi message hoặc email support@odoo.com

---

**Ngày tạo:** November 9, 2025  
**Version:** 1.0
