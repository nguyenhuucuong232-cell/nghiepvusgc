#!/usr/bin/env python3
"""Create test records in sgc_core models"""
import xmlrpc.client

url = "http://localhost:10019"
db = "odoo19"
username = "admin"
password = "admin"

print("=" * 80)
print("📝 CREATE TEST RECORDS IN SGC_CORE")
print("=" * 80)

common = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/common')
uid = common.authenticate(db, username, password, {})
models = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/object')

print(f"✅ Connected! UID: {uid}\n")

# 1. Create Payment Method
print("1️⃣  Creating Payment Method...")
try:
    payment_method_id = models.execute_kw(db, uid, password, 'co.payment.method', 'create', [{
        'name': 'Bank Transfer',
    }])
    print(f"   ✅ Created Payment Method #{payment_method_id}\n")
except Exception as e:
    print(f"   ❌ Error: {str(e)[:200]}\n")
    payment_method_id = None

# 2. Create Contract Type
print("2️⃣  Creating Contract Type...")
try:
    contract_type_id = models.execute_kw(db, uid, password, 'contract.type', 'create', [{
        'name': 'Service Contract',
        'code': 'SVC-001',
    }])
    print(f"   ✅ Created Contract Type #{contract_type_id}\n")
except Exception as e:
    print(f"   ❌ Error: {str(e)[:200]}\n")
    contract_type_id = None

# 3. Create CRM Area
print("3️⃣  Creating CRM Area...")
try:
    # Get admin user id
    admin_user = models.execute_kw(db, uid, password, 'res.users', 'search', [[('login', '=', 'admin')]], {'limit': 1})
    
    crm_area_id = models.execute_kw(db, uid, password, 'crm.area', 'create', [{
        'name': 'North Region',
        'director_id': admin_user[0] if admin_user else 2,
        'leader_ids': [(6, 0, [admin_user[0]] if admin_user else [2])],
    }])
    print(f"   ✅ Created CRM Area #{crm_area_id}\n")
except Exception as e:
    print(f"   ❌ Error: {str(e)[:200]}\n")
    crm_area_id = None

# 4. Create Overdue Reason
print("4️⃣  Creating Overdue Reason...")
try:
    overdue_reason_id = models.execute_kw(db, uid, password, 'co.contract.overdue.reason', 'create', [{
        'name': 'Customer Delay',
    }])
    print(f"   ✅ Created Overdue Reason #{overdue_reason_id}\n")
except Exception as e:
    print(f"   ❌ Error: {str(e)[:200]}\n")
    overdue_reason_id = None

# 5. Test res.partner with customer_code
print("5️⃣  Creating Partner with customer_code...")
try:
    partner_id = models.execute_kw(db, uid, password, 'res.partner', 'create', [{
        'name': 'Test Customer SGC',
        'customer_code': 'CUST-001',
        'email': 'test@sgc.com',
    }])
    print(f"   ✅ Created Partner #{partner_id} with customer_code\n")
    
    # Verify customer_code
    partner_data = models.execute_kw(db, uid, password, 'res.partner', 'read', 
                                      [partner_id], {'fields': ['name', 'customer_code']})
    print(f"   📋 Partner: {partner_data[0]['name']}, Code: {partner_data[0]['customer_code']}\n")
except Exception as e:
    print(f"   ❌ Error: {str(e)[:200]}\n")

# 6. Test sale.order with sgc_core fields
print("6️⃣  Creating Sale Order with sgc_core extensions...")
try:
    sale_order_id = models.execute_kw(db, uid, password, 'sale.order', 'create', [{
        'partner_id': partner_id if 'partner_id' in locals() else 1,
    }])
    print(f"   ✅ Created Sale Order #{sale_order_id}\n")
    
    # Read computed fields
    order_data = models.execute_kw(db, uid, password, 'sale.order', 'read',
                                    [sale_order_id], {'fields': ['name', 'team_ids_domain']})
    print(f"   📋 Sale Order: {order_data[0]['name']}")
    print(f"   📋 team_ids_domain: {order_data[0]['team_ids_domain']}\n")
except Exception as e:
    print(f"   ❌ Error: {str(e)[:200]}\n")

# 7. Test crm.lead with sgc_core fields
print("7️⃣  Creating CRM Lead with sgc_core extensions...")
try:
    lead_id = models.execute_kw(db, uid, password, 'crm.lead', 'create', [{
        'name': 'Test Lead SGC',
        'partner_id': partner_id if 'partner_id' in locals() else 1,
    }])
    print(f"   ✅ Created CRM Lead #{lead_id}\n")
    
    # Read computed fields
    lead_data = models.execute_kw(db, uid, password, 'crm.lead', 'read',
                                   [lead_id], {'fields': ['name', 'team_ids_domain']})
    print(f"   📋 Lead: {lead_data[0]['name']}")
    print(f"   📋 team_ids_domain: {lead_data[0]['team_ids_domain']}\n")
except Exception as e:
    print(f"   ❌ Error: {str(e)[:200]}\n")

print("=" * 80)
print("✅ RECORD CREATION TESTS COMPLETED!")
print("=" * 80)
print(f"\n💡 Access Odoo at: {url}/web")
print("   - Username: admin")
print("   - Password: admin")
print("\n📋 Check these menus:")
print("   - Settings → Technical → Models")
print("   - CRM → Leads")
print("   - Sales → Orders")
print("   - Contacts")
print("=" * 80)
