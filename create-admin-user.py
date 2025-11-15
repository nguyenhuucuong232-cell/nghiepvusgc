#!/usr/bin/env python3
"""
Script tạo tài khoản admin mới cho Odoo
Tài khoản: dev2 / dev2
Quyền: Tương đương admin
"""

import xmlrpc.client

# Cấu hình kết nối
url = "http://localhost:10019"
db = "odoo19"
username = "admin"
password = "admin"

# Kết nối Odoo
common = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/common')
uid = common.authenticate(db, username, password, {})

if not uid:
    print("❌ Không thể đăng nhập bằng tài khoản admin!")
    print("Kiểm tra lại username/password admin")
    exit(1)

print(f"✅ Đăng nhập thành công! UID: {uid}")

# Kết nối models
models = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/object')

# Lấy tất cả các công ty
company_ids = models.execute_kw(db, uid, password,
    'res.company', 'search', [[]])

print(f"✅ Tìm thấy {len(company_ids)} công ty")

# Lấy tất cả groups của user admin hiện tại
admin_user = models.execute_kw(db, uid, password,
    'res.users', 'read',
    [uid], {'fields': ['groups_id']})

admin_groups = admin_user[0]['groups_id']
print(f"✅ User admin có {len(admin_groups)} groups")

# Kiểm tra user dev2 đã tồn tại chưa
existing_user = models.execute_kw(db, uid, password,
    'res.users', 'search',
    [[['login', '=', 'dev2']]])

if existing_user:
    print("⚠️  User 'dev2' đã tồn tại!")
    print(f"   User ID: {existing_user[0]}")
    
    # Cập nhật quyền - copy tất cả groups từ admin
    models.execute_kw(db, uid, password,
        'res.users', 'write',
        [existing_user, {
            'groups_id': [(6, 0, admin_groups)],
            'company_ids': [(6, 0, company_ids)],
            'company_id': company_ids[0] if company_ids else False,
        }])
    print("✅ Đã cập nhật quyền admin cho user dev2!")
    print("\n🎉 THÔNG TIN ĐĂNG NHẬP:")
    print("=" * 50)
    print(f"URL: {url}")
    print(f"Database: {db}")
    print("Login: dev2")
    print("Password: dev2")
    print(f"Quyền: Admin (tương đương admin)")
    print(f"Số công ty truy cập: {len(company_ids)}")
    print("=" * 50)
else:
    # Tạo user mới - copy tất cả groups từ admin
    new_user_id = models.execute_kw(db, uid, password,
        'res.users', 'create',
        [{
            'name': 'Dev 2 Admin',
            'login': 'dev2',
            'password': 'dev2',
            'email': 'dev2@admin.com',
            'groups_id': [(6, 0, admin_groups)],
            'company_ids': [(6, 0, company_ids)],
            'company_id': company_ids[0] if company_ids else False,
        }])
    
    print(f"✅ Tạo user mới thành công! User ID: {new_user_id}")
    print("\n🎉 THÔNG TIN ĐĂNG NHẬP:")
    print("=" * 50)
    print(f"URL: {url}")
    print(f"Database: {db}")
    print("Login: dev2")
    print("Password: dev2")
    print(f"Quyền: Admin (tương đương admin)")
    print(f"Số công ty truy cập: {len(company_ids)}")
    print("=" * 50)

print("\n✅ Hoàn tất! Bạn có thể đăng nhập ngay!")
