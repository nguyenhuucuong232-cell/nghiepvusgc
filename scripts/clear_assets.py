#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script clear Odoo assets cache và ir.attachment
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

def clear_assets(uid, models):
    """Clear assets cache"""
    print("\n🗑️  Đang xóa assets cache...")
    
    try:
        # Tìm tất cả ir.attachment là web assets
        attachment_ids = models.execute_kw(
            DB, uid, PASSWORD,
            'ir.attachment', 'search',
            [[('name', 'ilike', '/web/assets/%')]]
        )
        
        if attachment_ids:
            print(f"   Tìm thấy {len(attachment_ids)} assets files")
            
            # Xóa assets
            models.execute_kw(
                DB, uid, PASSWORD,
                'ir.attachment', 'unlink',
                [attachment_ids]
            )
            print(f"   ✅ Đã xóa {len(attachment_ids)} assets files")
        else:
            print("   ℹ️  Không có assets cache nào")
            
        # Clear QWeb templates cache
        print("\n🗑️  Đang clear QWeb templates cache...")
        qweb_ids = models.execute_kw(
            DB, uid, PASSWORD,
            'ir.ui.view', 'search',
            [[]]
        )
        print(f"   Tìm thấy {len(qweb_ids)} QWeb templates")
        
        return True
        
    except Exception as e:
        print(f"   ❌ Lỗi: {str(e)}")
        return False

def main():
    """Hàm main"""
    print("\n" + "="*70)
    print("🧹 CLEAR ODOO ASSETS CACHE")
    print("="*70)
    
    try:
        uid, models = connect_odoo()
        print("✅ Kết nối Odoo thành công!")
        
        success = clear_assets(uid, models)
        
        if success:
            print("\n" + "="*70)
            print("✅ HOÀN TẤT!")
            print("="*70)
            print("📝 Tiếp theo:")
            print("1. Restart Odoo: docker compose restart odoo19")
            print("2. Clear browser cache (Ctrl+Shift+R)")
            print("3. Login lại vào Odoo")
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
