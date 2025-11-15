#!/usr/bin/env python3
"""Tạo user dev2 với quyền admin"""
import xmlrpc.client

url = "http://localhost:10019"
db = "odoo19"
username = "admin"
password = "admin"

# Kết nối
common = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/common')
uid = common.authenticate(db, username, password, {})

if not uid:
    print("❌ Không thể kết nối!")
    exit(1)

models = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/object')

# Kiểm tra dev2 đã tồn tại chưa
existing = models.execute_kw(db, uid, password,
    'res.users', 'search', [[['login', '=', 'dev2']]])

if existing:
    print(f"⚠️  User dev2 đã tồn tại (ID: {existing[0]})")
    user_id = existing[0]
else:
    # Tạo user mới (sẽ tự động có quyền cơ bản)
    user_id = models.execute_kw(db, uid, password,
        'res.users', 'create', [{
            'name': 'Dev 2 Admin',
            'login': 'dev2',
            'password': 'dev2',
            'email': 'dev2@admin.com',
        }])
    print(f"✅ Tạo user mới: ID {user_id}")

# Lấy tất cả công ty
companies = models.execute_kw(db, uid, password,
    'res.company', 'search', [[]])

# Cập nhật công ty
models.execute_kw(db, uid, password,
    'res.users', 'write',
    [[user_id], {
        'company_ids': [(6, 0, companies)],
        'company_id': companies[0] if companies else False,
    }])

print(f"✅ Đã cấp quyền truy cập {len(companies)} công ty")

# Lấy ID của admin group (base.group_system)
system_group = models.execute_kw(db, uid, password,
    'ir.model.data', 'search_read',
    [[['name', '=', 'group_system'], ['module', '=', 'base']]],
    {'fields': ['res_id'], 'limit': 1})

if system_group:
    group_id = system_group[0]['res_id']
    
    # Thêm vào group admin
    models.execute_kw(db, uid, password,
        'res.users', 'write',
        [[user_id], {
            'groups_id': [(4, group_id)]
        }])
    print(f"✅ Đã cấp quyền Admin (group_system)")

print("\n" + "=" * 60)
print("🎉 HOÀN TẤT! THÔNG TIN ĐĂNG NHẬP:")
print("=" * 60)
print(f"URL: http://192.168.1.234:10019")
print(f"Database: odoo19")
print(f"Login: dev2")
print(f"Password: dev2")
print(f"Quyền: Administrator")
print(f"Số công ty: {len(companies)}")
print("=" * 60)
