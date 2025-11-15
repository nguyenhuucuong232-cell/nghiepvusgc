# Hướng dẫn cài đặt thuế Việt Nam cho Odoo 19

## ✅ Module l10n_vn đã được cài đặt thành công!

### Bước 1: Thiết lập Chart of Accounts Việt Nam

1. **Truy cập Odoo**: Mở http://100.122.93.102:10019
2. **Đăng nhập** với tài khoản admin
3. **Vào Accounting > Accounting** (hoặc Kế toán > Kế toán)
4. **Click "Set up"** hoặc "Thiết lập" nếu chưa có chart of accounts
5. **Chọn package**: Vietnam - Accounting
6. **Điền thông tin công ty**:
   - Company: Tên công ty của bạn
   - Currency: VND (Việt Nam Đồng)
   - Bank Accounts: Thêm tài khoản ngân hàng nếu có
7. **Click "Apply"** để tạo chart of accounts

### Bước 2: Kiểm tra và tạo thuế Việt Nam

Sau khi tạo chart of accounts, các thuế Việt Nam cơ bản sẽ được tạo tự động. Để kiểm tra:

1. **Vào Accounting > Accounting > Taxes** (Kế toán > Thuế)
2. **Các thuế Việt Nam cơ bản** sẽ bao gồm:
   - Thuế GTGT 0%
   - Thuế GTGT 5%
   - Thuế GTGT 8%
   - Thuế GTGT 10%
   - Thuế nhập khẩu
   - Thuế thu nhập cá nhân

### Bước 3: Tạo thuế bổ sung (nếu cần)

Nếu cần tạo thuế bổ sung:

1. **Trong menu Taxes, click "Create"**
2. **Điền thông tin**:
   - Name: Tên thuế (VD: "Thuế GTGT 15%")
   - Tax Computation: Percentage of Price
   - Amount: 15.00
   - Tax Scope: Sales/Purchases
   - Country: Vietnam
3. **Save**

### Bước 4: Cấu hình thuế cho sản phẩm

1. **Vào Inventory > Products** (Tồn kho > Sản phẩm)
2. **Chọn sản phẩm** cần cấu hình thuế
3. **Tab Accounting**:
   - Customer Taxes: Chọn thuế áp dụng cho khách hàng
   - Vendor Taxes: Chọn thuế áp dụng cho nhà cung cấp
4. **Save**

### Bước 5: Kiểm tra báo cáo thuế

1. **Vào Accounting > Accounting > Tax Report** (Kế toán > Báo cáo thuế)
2. **Chọn kỳ báo cáo** và xem báo cáo thuế GTGT

## 📋 Các loại thuế Việt Nam phổ biến

| Loại thuế | Mức thuế | Áp dụng cho |
|-----------|----------|-------------|
| Thuế GTGT 0% | 0% | Xuất khẩu, dịch vụ xuất khẩu |
| Thuế GTGT 5% | 5% | Hàng hóa thiết yếu, sách, giáo dục |
| Thuế GTGT 8% | 8% | Phần mềm, dịch vụ công nghệ |
| Thuế GTGT 10% | 10% | Hàng hóa thông thường |
| Thuế NK | 0-45% | Hàng nhập khẩu |
| Thuế TNCN | 5% | Thu nhập cá nhân |

## ⚠️ Lưu ý quan trọng

- **Luôn backup** dữ liệu trước khi thay đổi cấu hình thuế
- **Kiểm tra kỹ** các thuế áp dụng cho sản phẩm
- **Tuân thủ pháp luật** thuế Việt Nam khi sử dụng
- **Cập nhật định kỳ** mức thuế theo quy định mới

## 🔧 Troubleshooting

Nếu gặp vấn đề:
1. **Restart Odoo**: `docker-compose restart odoo19`
2. **Kiểm tra logs**: `docker-compose logs odoo19`
3. **Update modules**: Trong Odoo, Apps > Update Apps List

## 📞 Hỗ trợ

Nếu cần hỗ trợ thêm, hãy cung cấp:
- Lỗi cụ thể gặp phải
- Screenshot nếu có thể
- Logs từ container Odoo