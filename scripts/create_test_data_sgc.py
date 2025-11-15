#!/usr/bin/env python3
"""
Script tạo dữ liệu test cho module sgc_core
"""
import xmlrpc.client

url = 'http://localhost:10019'
db = 'odoo19'
username = 'admin'
password = 'admin'

print("=" * 70)
print("🎯 TẠO DỮ LIỆU TEST CHO SGC_CORE")
print("=" * 70)

try:
    # Connect
    common = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/common')
    uid = common.authenticate(db, username, password, {})
    
    if not uid:
        print("❌ Không thể kết nối")
        exit(1)
    
    print(f"✅ Connected! UID: {uid}\n")
    
    models = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/object')
    
    # 1. Tạo CRM Area (vùng miền)
    print("📍 Tạo CRM Area...")
    try:
        area_id = models.execute_kw(db, uid, password, 'crm.area', 'create', [{
            'name': 'Miền Nam',
            'code': 'MN',
        }])
        print(f"   ✅ Created CRM Area ID: {area_id}")
    except Exception as e:
        print(f"   ⚠️  {str(e)[:100]}")
    
    # 2. Tạo Payment Method
    print("\n💳 Tạo Payment Method...")
    try:
        payment_method_id = models.execute_kw(db, uid, password, 'co.payment.method', 'create', [{
            'name': 'Chuyển khoản',
            'code': 'TT',
        }])
        print(f"   ✅ Created Payment Method ID: {payment_method_id}")
    except Exception as e:
        print(f"   ⚠️  {str(e)[:100]}")
    
    # 3. Tạo Contract Type
    print("\n📄 Tạo Contract Type...")
    try:
        contract_type_id = models.execute_kw(db, uid, password, 'contract.type', 'create', [{
            'name': 'Hợp đồng dịch vụ',
            'code': 'HDDV',
        }])
        print(f"   ✅ Created Contract Type ID: {contract_type_id}")
    except Exception as e:
        print(f"   ⚠️  {str(e)[:100]}")
    
    # 4. Check existing customers
    print("\n👥 Kiểm tra khách hàng...")
    partner_ids = models.execute_kw(db, uid, password, 'res.partner', 'search', [[('customer_rank', '>', 0)]], {'limit': 1})
    if partner_ids:
        partner_id = partner_ids[0]
        partner = models.execute_kw(db, uid, password, 'res.partner', 'read', [partner_id], {'fields': ['name']})
        print(f"   ✅ Có khách hàng: {partner[0]['name']} (ID: {partner_id})")
    else:
        print("   ℹ️  Chưa có khách hàng")
        # Tạo customer mới
        partner_id = models.execute_kw(db, uid, password, 'res.partner', 'create', [{
            'name': 'Công ty TNHH Test',
            'customer_rank': 1,
            'phone': '0901234567',
            'email': 'test@example.com',
        }])
        print(f"   ✅ Created customer ID: {partner_id}")
    
    # 5. Check products
    print("\n📦 Kiểm tra sản phẩm/dịch vụ...")
    product_ids = models.execute_kw(db, uid, password, 'product.product', 'search', [[('sale_ok', '=', True)]], {'limit': 1})
    if product_ids:
        product = models.execute_kw(db, uid, password, 'product.product', 'read', [product_ids[0]], {'fields': ['name']})
        print(f"   ✅ Có sản phẩm: {product[0]['name']} (ID: {product_ids[0]})")
    else:
        print("   ℹ️  Chưa có sản phẩm, tạo mới...")
        product_id = models.execute_kw(db, uid, password, 'product.product', 'create', [{
            'name': 'Dịch vụ môi trường',
            'type': 'service',
            'list_price': 5000000,
            'sale_ok': True,
        }])
        print(f"   ✅ Created product ID: {product_id}")
    
    print("\n" + "=" * 70)
    print("✅ HOÀN TẤT! Dữ liệu test đã được tạo")
    print("=" * 70)
    print("\n📝 BÂY GIỜ CÓ THỂ:")
    print("   1. Vào web: http://localhost:10019")
    print("   2. Login: admin / admin")
    print("   3. Test các chức năng của module sgc_core")
    print("=" * 70)
    
except Exception as e:
    print(f"\n❌ LỖI: {str(e)}")
    import traceback
    traceback.print_exc()
    exit(1)
