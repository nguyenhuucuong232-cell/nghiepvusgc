#!/usr/bin/env python3
import xmlrpc.client

url = 'http://localhost:10019'
db = 'odoo19'
username = 'admin'
password = 'admin'

# Connect
common = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/common')
uid = common.authenticate(db, username, password, {})
models = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/object')

print("=" * 70)
print("🧪 TEST CÁC MODELS")
print("=" * 70)
print(f"✅ Kết nối thành công! UID: {uid}\n")

# Test các models
test_models = [
    ('res.users', 'Users'),
    ('res.company', 'Company'),
    ('res.currency', 'Currency'),
    ('product.product', 'Product'),
    ('sale.order', 'Sale Order'),
    ('res.partner', 'Partner'),
    ('crm.lead', 'CRM Lead'),
    ('account.move', 'Invoice'),
]

for model_name, label in test_models:
    try:
        # Test search
        ids = models.execute_kw(db, uid, password, model_name, 'search', [[]], {'limit': 1})
        
        if ids:
            # Test read
            data = models.execute_kw(db, uid, password, model_name, 'read', [ids], {'fields': ['id', 'name']})
            print(f"✅ {label:20} - OK (ID: {ids[0]})")
        else:
            print(f"⚠️  {label:20} - Không có records")
            
    except Exception as e:
        error_str = str(e)[:100]
        print(f"❌ {label:20} - LỖI: {error_str}")

print("\n" + "=" * 70)
print("✅ HOÀN TẤT")
print("=" * 70)
