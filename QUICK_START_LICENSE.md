# 🚀 QUICK START: KÍCH HOẠT ENTERPRISE

## ⚡ TÓM TẮT NHANH

Bạn đã cài đặt **Odoo 19 Enterprise** nhưng chưa kích hoạt → Chỉ dùng được 1 tháng thử.

**Nguyên nhân**: Chưa nhập **Subscription Code** từ bản quyền đã mua.

---

## 🎯 KÍCH HOẠT NGAY (3 BƯỚC)

### 🔥 CÁCH 1: Dùng Script Tự Động (Khuyến nghị)

```bash
cd /home/sgc/odoo-19-docker-compose
./activate-license.sh
```

Script sẽ:
- ✅ Kiểm tra container
- ✅ Hỏi Subscription Code
- ✅ Mở browser tự động
- ✅ Hướng dẫn từng bước
- ✅ Lưu code an toàn

---

### 📝 CÁCH 2: Kích Hoạt Thủ Công (5 phút)

#### Bước 1: Lấy Subscription Code

**Từ Email Odoo:**
- Tìm email từ `no-reply@odoo.com` hoặc `sales@odoo.com`
- Subject: "Odoo Enterprise Subscription" hoặc "Welcome to Odoo"

**Từ Odoo.com:**
1. Truy cập: https://www.odoo.com/my/home
2. Đăng nhập tài khoản đã mua
3. Vào **My Account** → **Subscriptions**
4. Copy **Subscription Code** (dạng: `ODOO-ENTERPRISE-XXXXXXXXX`)

**Từ Partner/Đại lý:**
- Liên hệ đại lý nơi bạn mua license
- Yêu cầu gửi Subscription Code

**Không tìm thấy? Email Odoo:**
- support@odoo.com
- Cung cấp: Invoice number, email mua hàng, company name

#### Bước 2: Đăng nhập Odoo

```
URL: http://localhost:10019
Database: odoo19
Username: admin
Password: admin
```

#### Bước 3: Kích hoạt

1. Click **Settings** (⚙️) ở menu trên
2. Scroll xuống tìm **"Odoo Enterprise"** hoặc **"Subscription"**
3. Nhập **Subscription Code** vào field
4. Click **"Activate"** hoặc **"Register"**
5. Đợi thông báo: "Subscription activated successfully"

**Hoặc qua Database Manager:**
```
URL: http://localhost:10019/web/database/manager
Password: minhng.info
→ Chọn database odoo19 → Click "Register" → Nhập code
```

#### Bước 4: Kiểm tra thành công

✅ Vào **Settings** → Thấy:
- Expiration Date (Ngày hết hạn)
- Number of users (Số users)
- Status: **Active**

✅ Vào **Apps** → Search `Studio`, `Documents`, `Helpdesk`:
- Không còn watermark "Trial"
- Có thể cài đặt ngay

#### Bước 5: Restart Odoo

```bash
docker compose restart odoo19
```

---

## ✅ CHECKLIST

- [ ] Đã có Subscription Code
- [ ] Đã đăng nhập Odoo (admin/admin)
- [ ] Đã vào Settings
- [ ] Đã nhập code và Activate
- [ ] Đã thấy "Success" message
- [ ] Đã kiểm tra Expiration Date
- [ ] Đã test Enterprise apps (Studio, Documents)
- [ ] Đã restart Odoo

---

## 🔍 PHÂN BIỆT CÁC PHIÊN BẢN

| Tính năng | Community | Trial (1 tháng) | Enterprise (Có license) |
|-----------|-----------|-----------------|------------------------|
| Apps cơ bản | ✅ | ✅ | ✅ |
| Studio | ❌ | ✅ (Trial) | ✅ |
| Documents | ❌ | ✅ (Trial) | ✅ |
| Helpdesk | ❌ | ✅ (Trial) | ✅ |
| Sign | ❌ | ✅ (Trial) | ✅ |
| Planning | ❌ | ✅ (Trial) | ✅ |
| Watermark | ❌ | ⚠️ "Trial" | ❌ |
| Thời gian | ∞ | 1 tháng | Theo license |
| Support | Community | Limited | Full |

**Bạn hiện tại**: ⚠️ **Trial (1 tháng)** → Cần kích hoạt để dùng lâu dài!

---

## 💡 CÂU HỎI THƯỜNG GẶP

### ❓ Tôi mua license ở đâu?
- **Odoo.com**: https://www.odoo.com/pricing
- **Partner Việt Nam**: https://www.odoo.com/partners (tìm Vietnam)
- **Đại lý**: Các công ty tư vấn Odoo

### ❓ Giá bao nhiêu?
- **Standard**: $24.90/user/tháng (chỉ apps cơ bản)
- **Custom**: $37.40/user/tháng (full Enterprise apps)
- **Enterprise**: Liên hệ (license perpetual hoặc theo năm)

### ❓ 1 license dùng được cho bao nhiêu database?
- **1 Subscription Code** = **1 production database**
- Có thể tạo nhiều test/dev databases (không cần code, có watermark)

### ❓ Hết hạn thì sao?
- Hệ thống vẫn chạy nhưng không update được
- Không cài đặt thêm apps mới được
- Odoo sẽ email nhắc nhở trước 30 ngày

### ❓ Có thể dùng crack không?
- ❌ **KHÔNG KHUYẾN KHÍCH**
- Vi phạm bản quyền
- Không có support
- Không được update
- Rủi ro bảo mật cao

### ❓ Làm sao biết đã kích hoạt thành công?
```bash
# Cách 1: Xem trong Settings
Settings → Odoo Enterprise → Thấy Expiration Date

# Cách 2: Test Enterprise apps
Apps → Studio, Documents (không có watermark)

# Cách 3: Check logs
docker compose logs odoo19 | grep -i enterprise
```

---

## 🆘 TROUBLESHOOTING

### ⚠️ Không tìm thấy field "Subscription Code"
```bash
# Restart Odoo
docker compose restart odoo19

# Update apps list
Apps → Click "Update Apps List" (3 chấm góc trên)
```

### ⚠️ Báo lỗi "Invalid Subscription Code"
- Kiểm tra code có đúng không (copy đúng cả dấu gạch ngang)
- Kiểm tra internet: `docker compose exec odoo19 ping services.odoo.com`
- Code đã hết hạn? Liên hệ support@odoo.com

### ⚠️ Báo "Already registered"
- Database đã kích hoạt trước đó
- Giải pháp: Settings → Deregister → Nhập code mới

### ⚠️ Sau khi Activate vẫn hiện "Trial"
```bash
# Clear cache và restart
docker compose restart odoo19
# Logout → Login lại
# Ctrl+F5 refresh browser
```

---

## 📚 TÀI LIỆU THAM KHẢO

- 📘 **Hướng dẫn đầy đủ**: `HUONG_DAN_KICH_HOAT_LICENSE.md`
- 📗 **Enterprise setup**: `ENTERPRISE_SUCCESS.md`
- 📙 **Multi-company**: `ENVIRONMENTAL_COMPANIES.md`
- 📕 **Backup guide**: `BACKUP_GUIDE.md`

---

## 🔗 LINKS HỮU ÍCH

- **Odoo Pricing**: https://www.odoo.com/pricing
- **My Account**: https://www.odoo.com/my/home
- **Documentation**: https://www.odoo.com/documentation/19.0
- **Support**: https://www.odoo.com/help
- **Forum**: https://www.odoo.com/forum

---

## 🎯 BƯỚC TIẾP THEO SAU KHI KÍCH HOẠT

1. **Cài Enterprise Apps**:
   ```
   Apps → Remove filter → Install:
   - Studio (Tạo custom apps)
   - Documents (Quản lý tài liệu)
   - Helpdesk (Hỗ trợ khách hàng)
   - Sign (Chữ ký điện tử)
   - Planning (Lập kế hoạch)
   ```

2. **Setup Multi-Company**:
   ```
   Settings → Companies
   Activate advanced features cho từng công ty
   ```

3. **Train Users**:
   - Hướng dẫn sử dụng Enterprise features
   - Custom workflows với Studio
   - Advanced reporting

4. **Backup Regular**:
   ```bash
   ./setup-auto-backup.sh  # Tự động backup 4:00 sáng
   ```

---

**🎊 Chúc bạn kích hoạt thành công!**

**Thời gian**: 5-10 phút  
**Độ khó**: ⭐⭐☆☆☆ (Dễ)

---

*Created: November 9, 2025*  
*Version: 1.0*
