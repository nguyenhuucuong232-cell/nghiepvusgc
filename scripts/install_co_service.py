#!/usr/bin/env python3
"""Install co_service_management module with detailed error handling"""
import xmlrpc.client
import traceback

url = "http://localhost:10019"
db = "odoo19"
username = "admin"
password = "admin"

print("=" * 80)
print("🚀 CÀI ĐẶT MODULE CO_SERVICE_MANAGEMENT")
print("=" * 80)

try:
    # Connect
    print("🔌 Đang kết nối Odoo...")
    common = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/common')
    uid = common.authenticate(db, username, password, {})
    
    if not uid:
        print("❌ Kết nối thất bại! Kiểm tra credentials.")
        exit(1)
    
    print(f"✅ Đã kết nối! UID: {uid}\n")
    
    models = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/object')
    
    # Find module
    print("🔍 Tìm module co_service_management...")
    module = models.execute_kw(db, uid, password, 'ir.module.module', 'search_read',
                              [[['name', '=', 'co_service_management']]],
                              {'fields': ['name', 'state', 'summary']})
    
    if not module:
        print("❌ Không tìm thấy module co_service_management!")
        print("💡 Kiểm tra xem module có trong thư mục addons không:")
        print("   ls -la /home/sgc/odoo-19-docker-compose/addons/co_service_management/")
        exit(1)
    
    module_info = module[0]
    print(f"📦 Module: {module_info['name']}")
    print(f"📊 Trạng thái: {module_info['state']}")
    print(f"📝 Mô tả: {module_info.get('summary', 'N/A')}")
    
    if module_info['state'] == 'installed':
        print("✅ Module đã được cài đặt rồi!")
    else:
        print(f"\n🔄 Bắt đầu cài đặt module (state: {module_info['state']})...")
        print("⚠️  Quá trình này có thể mất 1-3 phút...")
        print()
        
        # Install module
        try:
            result = models.execute_kw(db, uid, password, 'ir.module.module', 'button_immediate_install',
                                     [[module_info['id']]])
            print("✅ Lệnh cài đặt đã được gửi!")
            
        except Exception as e:
            print("❌ LỖI KHI CÀI ĐẶT MODULE")
            print("=" * 80)
            error_str = str(e)
            
            # Parse common errors
            if "KeyError" in error_str and "None" in error_str:
                print("🔴 LỖI: KeyError: None")
                print("   → Có field với @api.depends() trỏ đến model None")
                print()
                print("📝 CÁCH SỬA:")
                print("   1. Kiểm tra các field có @api.depends() trong models/")
                print("   2. Tìm depends với model_name = None hoặc rỗng")
                print("   3. Sửa hoặc comment field đó")
                
            elif "ImportError" in error_str:
                print("🔴 LỖI: ImportError")
                print("   → Module dependency không được cài đặt")
                
            elif "ValueError" in error_str:
                print("🔴 LỖI: ValueError")
                print("   → Sai cú pháp field definition")
                
            else:
                print("🔴 LỖI: Lỗi không xác định")
            
            print()
            print("-" * 80)
            print("CHI TIẾT LỖI:")
            print("-" * 80)
            print(error_str)
            print()
            print("📁 CHECK LOGS:")
            print("   docker compose logs odoo19 --tail=100")
            exit(1)

except Exception as e:
    print("❌ LỖI KẾT NỐI:")
    print(str(e))
    traceback.print_exc()
    exit(1)

print("=" * 80)