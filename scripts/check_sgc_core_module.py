#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script update apps list và kiểm tra module sgc_core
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

def update_apps_list(uid, models):
    """Update apps list - Odoo 19 API không cần tham số"""
    print("\n🔄 Đang update apps list...")
    try:
        # Odoo 19: update_list() không nhận tham số list nữa
        models.execute_kw(
            DB, uid, PASSWORD,
            'ir.module.module', 'update_list', []
        )
        print("✅ Đã update apps list thành công!")
        return True
    except Exception as e:
        print(f"❌ Lỗi update apps list: {str(e)}")
        return False

def check_sgc_core_module(uid, models):
    """Kiểm tra module sgc_core"""
    print("\n🔍 Tìm kiếm module sgc_core...")
    
    try:
        modules = models.execute_kw(
            DB, uid, PASSWORD,
            'ir.module.module', 'search_read',
            [[['name', '=', 'sgc_core']]],
            {'fields': ['name', 'state', 'shortdesc', 'author', 'installed_version']}
        )
        
        if modules:
            module = modules[0]
            print(f"\n✅ TÌM THẤY MODULE SGC_CORE!")
            print(f"   📦 Tên: {module['name']}")
            print(f"   📝 Mô tả: {module['shortdesc']}")
            print(f"   👤 Tác giả: {module['author']}")
            print(f"   📊 Trạng thái: {module['state']}")
            if module.get('installed_version'):
                print(f"   🔢 Version: {module['installed_version']}")
            
            if module['state'] == 'uninstalled':
                print(f"\n   ⚠️  Module chưa cài đặt")
                print(f"   💡 Vào Apps → Tìm 'SGC Core Logic' → Install")
            elif module['state'] == 'installed':
                print(f"\n   ✅ Module đã cài đặt thành công!")
            elif module['state'] == 'to install':
                print(f"\n   🔄 Module đang chờ cài đặt...")
            elif module['state'] == 'to upgrade':
                print(f"\n   🔄 Module đang chờ nâng cấp...")
            
            return True
        else:
            print("❌ KHÔNG TÌM THẤY MODULE sgc_core!")
            print("   Có thể:")
            print("   1. Module chưa được Odoo scan")
            print("   2. Có lỗi trong __manifest__.py")
            print("   3. Đường dẫn custom_addons chưa đúng")
            return False
            
    except Exception as e:
        print(f"❌ Lỗi: {str(e)}")
        return False

def check_module_errors(uid, models):
    """Kiểm tra lỗi của module"""
    print("\n🔍 Kiểm tra lỗi module...")
    
    try:
        # Tìm tất cả modules có state = uninstallable
        error_modules = models.execute_kw(
            DB, uid, PASSWORD,
            'ir.module.module', 'search_read',
            [[['state', '=', 'uninstallable'], ['name', 'ilike', 'sgc']]],
            {'fields': ['name', 'shortdesc', 'latest_version']}
        )
        
        if error_modules:
            print(f"⚠️  Tìm thấy {len(error_modules)} module có lỗi:")
            for mod in error_modules:
                print(f"   - {mod['name']}: {mod['shortdesc']}")
        else:
            print("✅ Không có module nào bị lỗi")
            
    except Exception as e:
        print(f"❌ Lỗi kiểm tra: {str(e)}")

def main():
    """Hàm main"""
    print("\n" + "="*70)
    print("🔧 KIỂM TRA MODULE SGC_CORE")
    print("="*70)
    
    try:
        uid, models = connect_odoo()
        print("✅ Kết nối Odoo thành công!")
        
        # Update apps list
        update_apps_list(uid, models)
        
        # Check sgc_core module
        check_sgc_core_module(uid, models)
        
        # Check errors
        check_module_errors(uid, models)
        
        print("\n" + "="*70)
        print("📝 HƯỚNG DẪN TIẾP THEO:")
        print("="*70)
        print("1. Vào Odoo: http://localhost:10019")
        print("2. Click Apps (góc trên trái)")
        print("3. Xóa filter 'Apps' để thấy tất cả modules")
        print("4. Tìm 'SGC Core Logic'")
        print("5. Click Install")
        print("")
        print("⚠️  NẾU CÓ LỖI:")
        print("   - Xem logs: docker compose logs odoo19 | grep -i error")
        print("   - Kiểm tra __manifest__.py")
        print("   - Kiểm tra Python syntax trong models/")
        print("="*70 + "\n")
        
    except Exception as e:
        print(f"\n❌ LỖI: {str(e)}")
        import traceback
        traceback.print_exc()
        return False
    
    return True

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
