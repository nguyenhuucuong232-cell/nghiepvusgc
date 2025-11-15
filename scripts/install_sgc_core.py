#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script cài đặt module sgc_core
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

def install_module(uid, models):
    """Cài đặt module sgc_core"""
    print("\n🔄 Đang cài đặt module sgc_core...")
    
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
        print(f"✅ Tìm thấy module ID: {module_id}")
        
        # Kiểm tra trạng thái hiện tại
        module = models.execute_kw(
            DB, uid, PASSWORD,
            'ir.module.module', 'read',
            [module_id],
            {'fields': ['state', 'name']}
        )[0]
        
        print(f"📊 Trạng thái hiện tại: {module['state']}")
        
        if module['state'] == 'installed':
            print("✅ Module đã được cài đặt rồi!")
            return True
        
        # Cài đặt module
        print("\n🚀 Bắt đầu cài đặt...")
        print("⏳ Quá trình này có thể mất 1-2 phút...")
        print("⚠️  Nếu có lỗi, sẽ hiển thị chi tiết bên dưới.")
        
        try:
            models.execute_kw(
                DB, uid, PASSWORD,
                'ir.module.module', 'button_immediate_install',
                [[module_id]]
            )
            
            # Đợi một chút để Odoo xử lý
            time.sleep(5)
            
            # Kiểm tra lại trạng thái
            module = models.execute_kw(
                DB, uid, PASSWORD,
                'ir.module.module', 'read',
                [module_id],
                {'fields': ['state', 'name']}
            )[0]
            
            if module['state'] == 'installed':
                print("\n" + "="*70)
                print("🎉 CÀI ĐẶT THÀNH CÔNG!")
                print("="*70)
                print("✅ Module sgc_core đã được cài đặt!")
                print("\n📝 Tiếp theo:")
                print("1. Vào Odoo: http://localhost:10019")
                print("2. Kiểm tra menu mới")
                print("3. Test các chức năng")
                print("="*70 + "\n")
                return True
            else:
                print(f"\n⚠️  Trạng thái sau khi cài: {module['state']}")
                return False
                
        except xmlrpc.client.Fault as e:
            print("\n" + "="*70)
            print("❌ LỖI CÀI ĐẶT MODULE")
            print("="*70)
            print(f"\n{str(e)}\n")
            
            # Parse lỗi
            error_msg = str(e)
            
            if "ParseError" in error_msg:
                print("🔍 PHÂN TÍCH LỖI:")
                print("   ❌ Lỗi XML syntax trong file data")
                print("\n💡 CÁCH SỬA:")
                print("   1. Kiểm tra các file XML trong data/")
                print("   2. Đảm bảo tags đóng đúng")
                print("   3. Kiểm tra encoding UTF-8")
                
            elif "ImportError" in error_msg or "ModuleNotFoundError" in error_msg:
                print("🔍 PHÂN TÍCH LỖI:")
                print("   ❌ Thiếu module Python dependency")
                print("\n💡 CÁCH SỬA:")
                print("   1. Kiểm tra depends trong __manifest__.py")
                print("   2. Cài module phụ thuộc trước")
                print("   3. Kiểm tra import trong models/")
                
            elif "SyntaxError" in error_msg:
                print("🔍 PHÂN TÍCH LỖI:")
                print("   ❌ Lỗi Python syntax")
                print("\n💡 CÁCH SỬA:")
                print("   1. Kiểm tra Python syntax trong models/")
                print("   2. Xóa @api.multi, @api.one (deprecated)")
                print("   3. Kiểm tra indentation")
                
            elif "MissingError" in error_msg or "ValidationError" in error_msg:
                print("🔍 PHÂN TÍCH LỖI:")
                print("   ❌ Lỗi model/field không tồn tại")
                print("\n💡 CÁCH SỬA:")
                print("   1. Kiểm tra model_id trong XML")
                print("   2. Kiểm tra field references")
                print("   3. Module dependency có đủ không")
                
            else:
                print("🔍 PHÂN TÍCH:")
                print("   Chi tiết lỗi ở trên ⬆️")
                
            print("\n📝 DEBUG COMMANDS:")
            print("   docker compose logs odoo19 | grep -A 50 'ERROR odoo19'")
            print("   docker compose logs odoo19 | grep -i 'sgc_core'")
            print("="*70 + "\n")
            return False
            
    except Exception as e:
        print(f"\n❌ LỖI: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Hàm main"""
    print("\n" + "="*70)
    print("🚀 CÀI ĐẶT MODULE SGC_CORE")
    print("="*70)
    
    try:
        uid, models = connect_odoo()
        print("✅ Kết nối Odoo thành công!")
        
        success = install_module(uid, models)
        
        if not success:
            print("\n⚠️  Xem logs để debug:")
            print("    docker compose logs odoo19 | grep -A 100 'ERROR'")
            
        return success
        
    except Exception as e:
        print(f"\n❌ LỖI: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
