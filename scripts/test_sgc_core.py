#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script kiểm tra lỗi runtime của module sgc_core
"""

import xmlrpc.client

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

def test_models(uid, models):
    """Test các models của sgc_core"""
    print("\n🔍 Kiểm tra models của sgc_core...")
    
    test_models_list = [
        'signed.contract',
        'acceptance.minute',
        'recommend.payment',
        'sampling.record',
        'crm.area',
    ]
    
    for model_name in test_models_list:
        try:
            print(f"\n   Testing {model_name}...")
            
            # Thử search
            result = models.execute_kw(
                DB, uid, PASSWORD,
                model_name, 'search',
                [[]], {'limit': 1}
            )
            
            print(f"      ✅ {model_name} - OK")
            
        except xmlrpc.client.Fault as e:
            print(f"      ❌ {model_name} - LỖI:")
            error_msg = str(e)
            if "AccessError" in error_msg:
                print(f"         Access denied - thiếu security rules")
            elif "ValidationError" in error_msg:
                print(f"         Validation error - có constraint bị vi phạm")
            else:
                # Print first 200 chars of error
                print(f"         {error_msg[:200]}")

def test_inherited_models(uid, models):
    """Test inherited models"""
    print("\n🔍 Kiểm tra inherited models...")
    
    test_cases = [
        ('sale.order', 'team_ids_domain'),
        ('res.partner', 'team_id'),
        ('crm.lead', 'crm_area_id'),
        ('account.move', 'team_id'),
    ]
    
    for model_name, field_name in test_cases:
        try:
            print(f"\n   Testing {model_name}.{field_name}...")
            
            # Thử read field info
            fields_info = models.execute_kw(
                DB, uid, PASSWORD,
                model_name, 'fields_get',
                [[field_name]]
            )
            
            if field_name in fields_info:
                print(f"      ✅ {model_name}.{field_name} - OK")
            else:
                print(f"      ⚠️  {model_name}.{field_name} - Field not found")
            
        except xmlrpc.client.Fault as e:
            print(f"      ❌ {model_name}.{field_name} - LỖI: {str(e)[:150]}")

def main():
    """Hàm main"""
    print("\n" + "="*70)
    print("🧪 TEST MODULE SGC_CORE")
    print("="*70)
    
    try:
        uid, models = connect_odoo()
        print("✅ Kết nối Odoo thành công!")
        
        test_models(uid, models)
        test_inherited_models(uid, models)
        
        print("\n" + "="*70)
        print("✅ HOÀN TẤT KIỂM TRA")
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
