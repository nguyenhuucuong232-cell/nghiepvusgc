#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script kiểm tra lỗi khi load webclient
"""

import xmlrpc.client
import json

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

def test_webclient_load(uid, models):
    """Test load webclient menu"""
    print("\n🔍 Test load webclient menu...")
    
    try:
        # Test get menus
        menus = models.execute_kw(
            DB, uid, PASSWORD,
            'ir.ui.menu', 'search_read',
            [[]],
            {'fields': ['name', 'parent_id'], 'limit': 10}
        )
        
        print(f"   ✅ Load menu OK - {len(menus)} menus found")
        
        # Test load main menu
        result = models.execute_kw(
            DB, uid, PASSWORD,
            'ir.ui.menu', 'load_menus',
            [False]
        )
        
        print(f"   ✅ Load main menu OK")
        
        return True
        
    except xmlrpc.client.Fault as e:
        print(f"   ❌ LỖI load menu:")
        error_str = str(e)
        if "NameError" in error_str:
            print("      -> NameError: Có model/field không tồn tại")
        elif "KeyError" in error_str:
            print("      -> KeyError: Thiếu key trong dict")
        elif "AttributeError" in error_str:
            print("      -> AttributeError: Object thiếu attribute")
        
        # Print first 500 chars
        print(f"\n{error_str[:500]}")
        return False

def test_fields_view_get(uid, models):
    """Test fields_view_get của các models"""
    print("\n🔍 Test fields_view_get...")
    
    test_models = [
        'sale.order',
        'res.partner', 
        'crm.lead',
    ]
    
    for model_name in test_models:
        try:
            result = models.execute_kw(
                DB, uid, PASSWORD,
                model_name, 'fields_view_get',
                [],
                {'view_type': 'form'}
            )
            print(f"   ✅ {model_name} - OK")
        except xmlrpc.client.Fault as e:
            print(f"   ❌ {model_name} - LỖI:")
            error_str = str(e)
            print(f"      {error_str[:200]}")

def main():
    """Hàm main"""
    print("\n" + "="*70)
    print("🧪 KIỂM TRA WEBCLIENT")
    print("="*70)
    
    try:
        uid, models = connect_odoo()
        print("✅ Kết nối Odoo thành công!")
        
        test_webclient_load(uid, models)
        test_fields_view_get(uid, models)
        
        print("\n" + "="*70)
        print("✅ HOÀN TẤT")
        print("="*70 + "\n")
        
        return True
        
    except Exception as e:
        print(f"\n❌ LỖI: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
