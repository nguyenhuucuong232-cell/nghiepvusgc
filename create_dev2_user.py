# Tạo tài khoản dev2 với quyền admin
user = env['res.users'].create({
    'name': 'Dev 2 Admin',
    'login': 'dev2',
    'password': 'dev2',
    'email': 'dev2@admin.com',
})

# Copy tất cả groups từ admin
admin_user = env.ref('base.user_admin')
user.groups_id = admin_user.groups_id

# Cho phép truy cập tất cả công ty
companies = env['res.company'].search([])
user.company_ids = companies
user.company_id = companies[0]

env.cr.commit()

print("=" * 60)
print("✅ TẠO TÀI KHOẢN THÀNH CÔNG!")
print("=" * 60)
print(f"URL: http://192.168.1.234:10019")
print(f"Database: odoo19")
print(f"Login: dev2")
print(f"Password: dev2")
print(f"Quyền: Admin (giống hệt admin)")
print(f"Số công ty: {len(companies)}")
print("=" * 60)
