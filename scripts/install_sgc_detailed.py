#!/usr/bin/env python3
"""
Script cài đặt module sgc_core với error handling tốt hơn
"""
import xmlrpc.client
import time
import sys

url = 'http://localhost:10019'
db = 'odoo19'
username = 'admin'
password = 'admin'

print("=" * 80)
print("🚀 CÀI ĐẶT MODULE SGC_CORE")
print("=" * 80)

try:
    # Connect
    print("🔌 Đang kết nối Odoo...")
    common = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/common')
    uid = common.authenticate(db, username, password, {})
    
    if not uid:
        print("❌ KHÔNG THỂ KẾT NỐI - Kiểm tra Odoo đang chạy")
        sys.exit(1)
    
    print(f"✅ Đã kết nối! UID: {uid}\n")
    
    models = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/object')
    
    # Find module
    print("🔍 Tìm module sgc_core...")
    module_ids = models.execute_kw(db, uid, password, 'ir.module.module', 'search', 
                                   [[('name', '=', 'sgc_core')]])
    
    if not module_ids:
        print("❌ Module sgc_core không tìm thấy trong addons path!")
        print("   Kiểm tra: custom_addons/sgc_core có tồn tại không?")
        sys.exit(1)
    
    # Get current state
    module = models.execute_kw(db, uid, password, 'ir.module.module', 'read', 
                               [module_ids], {'fields': ['name', 'state', 'summary']})[0]
    
    print(f"📦 Module: {module['name']}")
    print(f"📊 Trạng thái: {module['state']}")
    if module.get('summary'):
        print(f"📝 Mô tả: {module['summary']}")
    print()
    
    if module['state'] == 'installed':
        print("✅ MODULE ĐÃ ĐƯỢC CÀI ĐẶT!")
        print("\n🎯 Test các model...")
        
        # Test các model chính
        test_models = [
            'crm.area',
            'signed.contract',
            'acceptance.minute',
            'recommend.payment',
            'contract.type',
            'co.payment.method',
        ]
        
        for model_name in test_models:
            try:
                count = models.execute_kw(db, uid, password, model_name, 'search_count', [[]])
                print(f"   ✅ {model_name:30} - {count} records")
            except Exception as e:
                error = str(e)[:100]
                print(f"   ❌ {model_name:30} - LỖI: {error}")
        
        print("\n" + "=" * 80)
        print("✅ MODULE HOẠT ĐỘNG BÌNH THƯỜNG!")
        print("=" * 80)
        sys.exit(0)
    
    elif module['state'] in ['to install', 'to upgrade']:
        print(f"⏳ Module đang ở trạng thái: {module['state']}")
        print("   Restart Odoo để hoàn tất cài đặt")
        sys.exit(0)
    
    else:
        print(f"🔄 Bắt đầu cài đặt module (state: {module['state']})...")
        print("⚠️  Quá trình này có thể mất 1-3 phút...")
        print()
        
        # Install
        try:
            result = models.execute_kw(db, uid, password, 'ir.module.module', 
                                      'button_immediate_install', [module_ids])
            print("✅ Lệnh cài đặt đã được gửi!")
            
        except xmlrpc.client.Fault as fault:
            print("=" * 80)
            print("❌ LỖI KHI CÀI ĐẶT MODULE")
            print("=" * 80)
            
            error_msg = fault.faultString
            
            # Parse error để tìm root cause
            if 'KeyError: None' in error_msg:
                print("\n🔴 LỖI: KeyError: None")
                print("   → Có field với @api.depends() trỏ đến model None")
                print()
                print("📝 CÁCH SỬA:")
                print("   1. Kiểm tra các field có @api.depends() trong models/")
                print("   2. Tìm depends với model_name = None hoặc rỗng")
                print("   3. Sửa hoặc comment field đó")
                
            elif 'related=' in error_msg and 'Many2many' in error_msg:
                print("\n🔴 LỖI: Related field trỏ đến Many2many")
                print("   → Không thể dùng related= với Many2many field")
                print()
                print("📝 CÁCH SỬA:")
                print("   1. Chuyển related= thành compute=")
                print("   2. Viết @api.depends() và hàm _compute_")
                
            elif 'ValidationError' in error_msg:
                print("\n🔴 LỖI: Validation Error")
                print("   → Data hoặc constraint không hợp lệ")
                
            else:
                print("\n🔴 LỖI KHÔNG XÁC ĐỊNH:")
            
            # Print full error
            print("\n" + "-" * 80)
            print("CHI TIẾT LỖI:")
            print("-" * 80)
            
            # Extract traceback
            lines = error_msg.split('\\n')
            for i, line in enumerate(lines):
                if 'File' in line or 'Error' in line or 'KeyError' in line:
                    print(line)
                    # Print next few lines for context
                    for j in range(i+1, min(i+3, len(lines))):
                        if lines[j].strip():
                            print(lines[j])
            
            print("-" * 80)
            print()
            print("📁 CHECK LOGS:")
            print("   docker compose logs odoo19 --tail=100")
            print()
            print("=" * 80)
            sys.exit(1)

except Exception as e:
    print("\n" + "=" * 80)
    print("❌ LỖI KHÔNG MONG ĐỢI")
    print("=" * 80)
    print(f"\n{type(e).__name__}: {str(e)}\n")
    
    import traceback
    print("TRACEBACK:")
    print("-" * 80)
    traceback.print_exc()
    print("-" * 80)
    sys.exit(1)
