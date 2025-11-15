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
print("🧪 TEST FIELDS_VIEW_GET CỤ THỂ")
print("=" * 70)

# Test từng model một với chi tiết lỗi đầy đủ
test_models = ['sale.order', 'res.partner', 'crm.lead']

for model in test_models:
    print(f"\n🔍 Testing {model}...")
    try:
        result = models.execute_kw(db, uid, password, model, 'fields_view_get', [], {'view_type': 'form'})
        print(f"   ✅ OK - View có {len(result.get('fields', {}))} fields")
    except Exception as e:
        print(f"   ❌ LỖI:")
        # Print full error
        print(f"      {str(e)}")

print("\n" + "=" * 70)
