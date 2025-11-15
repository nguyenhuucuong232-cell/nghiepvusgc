# 🔐 THÔNG TIN ĐĂNG NHẬP 10 CÔNG TY MÔI TRƯỜNG

## 📊 Database: `odoo19`
**Master Password:** `minhng.info`

## 👤 ADMIN CHÍNH (SUPER ADMIN)
**Tên đăng nhập:** `admin`  
**Password:** `admin`  
**Quyền hạn:** Quản trị toàn bộ hệ thống, quản lý tất cả công ty

---

## 🏢 DANH SÁCH CÔNG TY & THÔNG TIN ĐĂNG NHẬP

### 1. 🌱 Công ty TNHH Quan Trắc Môi Trường Xanh
- **Tên đăng nhập:** `quantrac.xanh`
- **Email:** `admin@quantracxanh.vn`
- **Password:** `xanh2025`
- **Địa chỉ:** TP. Hồ Chí Minh
- **Lĩnh vực:** Quan trắc môi trường không khí, nước, đất
- **MST:** 0312456789

### 2. 👷 Công ty Cổ phần Môi Trường và An Toàn Lao Động Miền Nam
- **Tên đăng nhập:** `mtld.miennam`
- **Email:** `admin@mtldmiennam.vn`
- **Password:** `laodong2025`
- **Địa chỉ:** Tiền Giang
- **Lĩnh vực:** Quan trắc môi trường lao động, an toàn lao động
- **MST:** 1700234567

### 3. 💧 Công ty TNHH Xử Lý Nước Thải Công Nghiệp Đồng Nai
- **Tên đăng nhập:** `nuocthai.dongnai`
- **Email:** `admin@dongnaiwater.vn`
- **Password:** `nuoc2025`
- **Địa chỉ:** Đồng Nai
- **Lĩnh vực:** Xử lý nước thải công nghiệp, sinh hoạt
- **MST:** 3600345678

### 4. 🌍 Trung Tâm Tư Vấn Môi Trường và Năng Lượng Bền Vững
- **Tên đăng nhập:** `tuvan.benvung`
- **Email:** `admin@moitruongbenvung.vn`
- **Password:** `benvung2025`
- **Địa chỉ:** Bình Dương
- **Lĩnh vực:** Tư vấn môi trường, năng lượng sạch
- **MST:** 3700456789

### 5. 🌫️ Công ty TNHH Kiểm Kê Khí Nhà Kính và Tín Chỉ Carbon
- **Tên đăng nhập:** `khi.carbon`
- **Email:** `admin@ghginventory.vn`
- **Password:** `carbon2025`
- **Địa chỉ:** Cần Thơ
- **Lĩnh vực:** Kiểm kê khí nhà kính, tín chỉ carbon
- **MST:** 1800567890

### 6. 🔬 Công ty Cổ phần Phân Tích Môi Trường Miền Tây
- **Tên đăng nhập:** `phantich.mientay`
- **Email:** `admin@envilab-mt.vn`
- **Password:** `lab2025`
- **Địa chỉ:** Sóc Trăng
- **Lĩnh vực:** Phân tích mẫu môi trường
- **MST:** 3400678901

### 7. 🏭 Công ty TNHH Quan Trắc Môi Trường Lao Động An Toàn
- **Tên đăng nhập:** `quantrac.vungtau`
- **Email:** `admin@ohsmonitoring.vn`
- **Password:** `ohs2025`
- **Địa chỉ:** Bà Rịa - Vũng Tàu
- **Lĩnh vực:** Quan trắc môi trường lao động
- **MST:** 3500789012

### 8. 🚰 Công ty TNHH Giải Pháp Xử Lý Nước Thải Đô Thị
- **Tên đăng nhập:** `giaiphap.nuoc`
- **Email:** `admin@urbancleaning.vn`
- **Password:** `urban2025`
- **Địa chỉ:** Bình Dương
- **Lĩnh vực:** Xử lý nước thải đô thị
- **MST:** 3700890123

### 9. 📋 Công ty Cổ phần Tư Vấn và Đánh Giá Tác Động Môi Trường
- **Tên đăng nhập:** `danhgia.eia`
- **Email:** `admin@enviconsulting.vn`
- **Password:** `eia2025`
- **Địa chỉ:** Vĩnh Long
- **Lĩnh vực:** Đánh giá tác động môi trường (EIA)
- **MST:** 3300901234

### 10. 🔧 Trung Tâm Nghiên Cứu và Ứng Dụng Công Nghệ Môi Trường
- **Tên đăng nhập:** `nghiencuu.mt`
- **Email:** `admin@envitech.vn`
- **Password:** `tech2025`
- **Địa chỉ:** An Giang
- **Lĩnh vực:** Nghiên cứu công nghệ môi trường
- **MST:** 3200012345

---

## 📝 QUY TẮC ĐẶT TÊN MẬT KHẨU

**Pattern:** `[keyword]2025`
- Dễ nhớ, có năm hiện tại
- Ví dụ: xanh2025, nuoc2025, carbon2025

**Username:** `[linhvuc].[vitri]`
- Ví dụ: quantrac.xanh, nuocthai.dongnai

---

## 🎯 CÁCH TẠO USER CHO TỪNG CÔNG TY

### Bước 1: Đăng nhập Odoo với Admin chính
```
URL: http://localhost:10019
Database: odoo19
Username: admin
Password: admin
```

### Bước 2: Tạo User cho mỗi công ty

**Vào: Settings → Users & Companies → Users → Create**

Điền thông tin:
- **Name:** Tên công ty (ví dụ: Quan Trắc Xanh)
- **Email Address:** Email công ty (ví dụ: admin@quantracxanh.vn)
- **Password:** Mật khẩu (ví dụ: xanh2025)
- **Companies:** Chọn công ty tương ứng

**Access Rights:**
- Chọn vai trò phù hợp:
  - `Employee` - Nhân viên thông thường
  - `User - All Documents` - Xem tất cả tài liệu
  - `Administrator` - Quản trị viên công ty

### Bước 3: Phân quyền cho từng công ty

**Settings → Users & Companies → Companies**

Chọn công ty → Tab **Users** → Thêm users vào công ty

---

## 🔧 HƯỚNG DẪN TÙY CHỈNH CÔNG TY

### A. Thay đổi Logo công ty

1. **Vào Settings → Companies → Companies**
2. Chọn công ty cần sửa
3. Click vào ảnh logo → Upload logo mới
4. Khuyến nghị: 
   - Kích thước: 200x200px hoặc 400x400px
   - Format: PNG với nền trong suốt
   - Dung lượng: < 500KB

### B. Cập nhật thông tin liên hệ

**Settings → Companies → Companies → [Chọn công ty]**

Có thể sửa:
- ✅ Tên công ty
- ✅ Địa chỉ (Street, Street2, City, Zip)
- ✅ Số điện thoại, Email
- ✅ Website
- ✅ Mã số thuế (VAT)
- ✅ Ngành nghề kinh doanh

### C. Thêm thông tin ngân hàng

**Settings → Companies → Companies → [Chọn công ty] → Tab Bank Accounts**

1. Click **Add a line**
2. Điền:
   - Bank: Tên ngân hàng (VCB, Vietinbank, etc.)
   - Account Number: Số tài khoản
   - Account Holder Name: Tên chủ tài khoản

### D. Cấu hình tiền tệ và thuế

**Settings → Companies → Companies → [Chọn công ty] → Tab Configuration**

- **Currency:** VND (Vietnamese Dong)
- **Tax ID:** Mã số thuế
- **Company Registry:** Số đăng ký kinh doanh

### E. Thiết lập chữ ký điện tử

**Settings → Companies → Companies → [Chọn công ty] → Tab Report**

- Upload chữ ký người đại diện
- Điền tên, chức vụ người ký

### F. Tùy chỉnh header/footer báo cáo

**Settings → Companies → Companies → [Chọn công ty] → Tab Report**

Có thể chỉnh:
- Report Header: Tiêu đề báo cáo
- Report Footer: Chân trang báo cáo
- Paper Format: Khổ giấy (A4, Letter, etc.)

---

## 📊 CẤU TRÚC TỔ CHỨC ĐỀ XUẤT

### Mỗi công ty nên có:

**1. Departments (Phòng ban):**
- Phòng Kỹ thuật
- Phòng Kinh doanh
- Phòng Hành chính
- Phòng Kế toán

**2. Job Positions (Vị trí):**
- Giám đốc
- Phó giám đốc
- Trưởng phòng
- Nhân viên kỹ thuật
- Kế toán

**3. Tạo phòng ban:**
```
Settings → Users & Companies → Departments → Create
```

---

## 🔍 MẸO SỬ DỤNG MULTI-COMPANY

### 1. Chuyển đổi giữa các công ty:
- Click vào tên công ty ở góc trên bên phải
- Chọn công ty muốn làm việc
- Hoặc chọn nhiều công ty cùng lúc

### 2. Lọc dữ liệu theo công ty:
- Hầu hết các view đều có filter theo công ty
- Sử dụng: `Filters → Company → [Chọn công ty]`

### 3. Báo cáo theo công ty:
- Vào menu Reporting của từng module
- Filter theo công ty
- Export Excel/PDF

---

## ⚠️ LƯU Ý QUAN TRỌNG

### Bảo mật:
- ✅ Đổi Master Password mặc định `minhng.info`
- ✅ Tạo password mạnh hơn cho môi trường production
- ✅ Kích hoạt Two-Factor Authentication (2FA)

### Multi-company:
- ✅ Mỗi công ty có dữ liệu riêng biệt
- ✅ User có thể làm việc cho nhiều công ty
- ✅ Phân quyền cẩn thận để tránh xem nhầm dữ liệu

### Backup:
- ✅ Đã cài đặt backup tự động 4:00 sáng
- ✅ Backup thủ công trước khi thay đổi lớn
- ✅ Test restore định kỳ

---

## 📞 LIÊN HỆ HỖ TRỢ

Nếu cần hỗ trợ:
1. Xem tài liệu: `/home/sgc/odoo-19-docker-compose/ENVIRONMENTAL_COMPANIES.md`
2. Xem logs: `docker compose logs -f odoo19`
3. Restart Odoo: `docker compose restart odoo19`

---

**Tạo bởi:** Odoo 19 Auto Setup Script  
**Ngày tạo:** November 8, 2025  
**Version:** 1.0
