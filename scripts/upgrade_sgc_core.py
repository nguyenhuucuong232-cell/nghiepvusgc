#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script upgrade module sgc_core
"""

import xmlrpc.client
import time

URL = "http://localhost:10019"
DB = "odoo19"
USERNAME = "admin"
PASSWORD = "admin"

def connect_odoo():
    """Kết nối tới Odoo"""
    common = xmlrpc.client.ServerProxy(f'{URL}/xmlrpc/2/common')
    uid = common.authenticate(DB, USERNAME, PASSWORD, {})
    
    if not uid:
        raise Exception("Không thể xác thực!")
    
    models = xmlrpc.client.ServerProxy(f'{URL}/xmlrpc/2/object')
    return uid, models

def upgrade_module(uid, models):
    """Upgrade module sgc_core"""
    print("\n🔄 Đang upgrade module sgc_core...")
    
    try:
        # Tìm module
        module_ids = models.execute_kw(
            DB, uid, PASSWORD,
            'ir.module.module', 'search',
            [[['name', '=', 'sgc_core']]]
        )
        
        if not module_ids:
            print("❌ Không tìm thấy module sgc_core!")
            return False
        
        module_id = module_ids[0]
        
        # Upgrade module
        models.execute_kw(
            DB, uid, PASSWORD,
            'ir.module.module', 'button_immediate_upgrade',
            [[module_id]]
        )
        
        print("✅ Đã upgrade module thành công!")
        return True
            
    except xmlrpc.client.Fault as e:
        print(f"\n❌ LỖI: {str(e)}")
        return False

def main():
    """Hàm main"""
    print("\n" + "="*70)
    print("🔄 UPGRADE MODULE SGC_CORE")
    print("="*70)
    
    try:
        uid, models = connect_odoo()
        print("✅ Kết nối Odoo thành công!")
        
        success = upgrade_module(uid, models)
        
        if success:
            print("\n" + "="*70)
            print("✅ HOÀN TẤT!")
            print("="*70)
            print("📝 Tiếp theo:")
            print("1. Clear browser cache (Ctrl+Shift+R)")
            print("2. Login lại vào Odoo")
            print("="*70 + "\n")
        
        return success
        
    except Exception as e:
        print(f"\n❌ LỖI: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
