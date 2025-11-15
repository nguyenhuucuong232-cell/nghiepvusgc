#!/usr/bin/env python3
"""
Script cài đặt nhanh module sgc_core
"""
import xmlrpc.client
import time

url = 'http://localhost:10019'
db = 'odoo19'
username = 'admin'
password = 'admin'

print("=" * 70)
print("🚀 QUICK INSTALL SGC_CORE")
print("=" * 70)

try:
    # Connect
    common = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/common')
    uid = common.authenticate(db, username, password, {})
    
    if not uid:
        print("❌ Không thể kết nối - kiểm tra Odoo đã chạy chưa")
        exit(1)
    
    print(f"✅ Connected! UID: {uid}\n")
    
    models = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/object')
    
    # Find module
    module_ids = models.execute_kw(db, uid, password, 'ir.module.module', 'search', [[('name', '=', 'sgc_core')]])
    
    if not module_ids:
        print("❌ Module sgc_core không tìm thấy!")
        exit(1)
    
    # Get current state
    module = models.execute_kw(db, uid, password, 'ir.module.module', 'read', [module_ids], {'fields': ['name', 'state']})
    print(f"📦 Module: {module[0]['name']}")
    print(f"📊 State: {module[0]['state']}\n")
    
    if module[0]['state'] == 'installed':
        print("✅ Module đã được installed!")
    else:
        print("🔄 Installing module...")
        # Install
        result = models.execute_kw(db, uid, password, 'ir.module.module', 'button_immediate_install', [module_ids])
        print("✅ Install command sent!")
        print("⏳ Đợi 30s để module install...")
        time.sleep(30)
        
        # Check again
        module = models.execute_kw(db, uid, password, 'ir.module.module', 'read', [module_ids], {'fields': ['state']})
        print(f"📊 New state: {module[0]['state']}")
        
        if module[0]['state'] == 'installed':
            print("\n🎉 INSTALLED SUCCESSFULLY!")
        else:
            print(f"\n⚠️  State: {module[0]['state']}")
    
    print("\n" + "=" * 70)
    
except Exception as e:
    print(f"\n❌ LỖI: {str(e)[:500]}")
    exit(1)
