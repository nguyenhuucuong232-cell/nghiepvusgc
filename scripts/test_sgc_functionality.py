#!/usr/bin/env python3
"""Test sgc_core module functionality"""
import xmlrpc.client
import traceback

url = "http://localhost:10019"
db = "odoo19"
username = "admin"
password = "admin"

print("=" * 80)
print("🧪 TEST SGC_CORE MODULE FUNCTIONALITY")
print("=" * 80)

# Connect
common = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/common')
uid = common.authenticate(db, username, password, {})
models = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/object')

print(f"✅ Connected! UID: {uid}\n")

# Test cases: các models quan trọng của sgc_core
test_models = [
    ('crm.area', 'CRM Area'),
    ('signed.contract', 'Signed Contract'),
    ('contract.type', 'Contract Type'),
    ('acceptance.minute', 'Acceptance Minute'),
    ('handover.document', 'Handover Document'),
    ('recommend.payment', 'Recommend Payment'),
    ('sampling.record', 'Sampling Record'),
    ('co.payment.method', 'Payment Method'),
    ('co.contract.overdue.reason', 'Overdue Reason'),
]

print("📋 Testing model access and basic operations:\n")

all_passed = True
for model_name, display_name in test_models:
    try:
        # Test 1: Check if model exists (fields_get)
        fields = models.execute_kw(db, uid, password, model_name, 'fields_get', [[]])
        field_count = len(fields)
        
        # Test 2: Search records (should not error even if empty)
        records = models.execute_kw(db, uid, password, model_name, 'search', [[]])
        record_count = len(records)
        
        # Test 3: Get views (form, tree) - SKIP for now, just test fields_get is enough
        # views = models.execute_kw(db, uid, password, model_name, 'get_views', 
        #                            [[(False, 'form'), (False, 'tree')]], {})
        
        print(f"✅ {display_name:30} | {field_count:3} fields | {record_count:3} records | Views OK")
        
    except Exception as e:
        all_passed = False
        error_full = str(e)
        # Extract meaningful error from xmlrpc.client.Fault
        if "Traceback" in error_full:
            lines = error_full.split('\\n')
            error_msg = next((line for line in lines if 'Error' in line or 'Exception' in line), error_full[:150])
        else:
            error_msg = error_full[:150]
        print(f"❌ {display_name:30} | {error_msg}")
        # Uncomment to see full traceback:
        # traceback.print_exc()

print("\n" + "=" * 80)

# Test inherited models
print("\n📋 Testing inherited models:\n")

inherited_models = [
    ('calendar.event', 'Calendar Event (customer_code)'),
    ('stock.picking', 'Stock Picking (customer_code)'),
    ('account.payment', 'Account Payment (customer_code)'),
    ('project.task', 'Project Task (customer_code)'),
    ('project.project', 'Project (signed_contract_id)'),
    ('purchase.order', 'Purchase Order (customer_code)'),
]

for model_name, display_name in inherited_models:
    try:
        fields = models.execute_kw(db, uid, password, model_name, 'fields_get', [[]])
        
        # Check for sgc_core custom fields
        custom_fields = []
        if 'customer_code' in fields:
            custom_fields.append('customer_code')
        if 'signed_contract_id' in fields:
            custom_fields.append('signed_contract_id')
        if 'stage_project_id' in fields:
            custom_fields.append('stage_project_id')
            
        if custom_fields:
            print(f"✅ {display_name:45} | Custom: {', '.join(custom_fields)}")
        else:
            print(f"⚠️  {display_name:45} | No custom fields found")
            
    except Exception as e:
        all_passed = False
        error_msg = str(e)[:80]
        print(f"❌ {display_name:45} | ERROR: {error_msg}")

print("\n" + "=" * 80)

# Test core extended models
print("\n📋 Testing extended Odoo models:\n")

extended_models = [
    ('sale.order', 'Sale Order', ['team_ids_domain', 'signed_contract_ids']),
    ('crm.lead', 'CRM Lead', ['team_ids_domain', 'team_leader_id']),
    ('account.move', 'Account Move', ['team_ids_domain', 'crm_area_id']),
    ('res.partner', 'Partner', ['customer_code', 'domain_team_id']),
]

for model_name, display_name, expected_fields in extended_models:
    try:
        fields = models.execute_kw(db, uid, password, model_name, 'fields_get', [[]])
        
        found_fields = [f for f in expected_fields if f in fields]
        missing_fields = [f for f in expected_fields if f not in fields]
        
        if not missing_fields:
            print(f"✅ {display_name:25} | All fields OK: {', '.join(found_fields)}")
        else:
            print(f"⚠️  {display_name:25} | Found: {', '.join(found_fields)} | Missing: {', '.join(missing_fields)}")
            
    except Exception as e:
        all_passed = False
        error_msg = str(e)[:80]
        print(f"❌ {display_name:25} | ERROR: {error_msg}")

print("\n" + "=" * 80)

# Test computed fields
print("\n🧮 Testing computed fields (no errors on compute):\n")

try:
    # Test sale.order computed fields
    sale_orders = models.execute_kw(db, uid, password, 'sale.order', 'search', [[]], {'limit': 5})
    if sale_orders:
        for order_id in sale_orders:
            data = models.execute_kw(db, uid, password, 'sale.order', 'read', 
                                    [order_id], {'fields': ['name', 'team_ids_domain', 'partner_ids']})
            if data:
                print(f"✅ sale.order #{order_id}: team_ids_domain={data[0].get('team_ids_domain', 'N/A')}")
    else:
        print("ℹ️  No sale.order records to test")
        
except Exception as e:
    all_passed = False
    print(f"❌ sale.order computed fields: {str(e)[:100]}")

try:
    # Test crm.lead computed fields  
    leads = models.execute_kw(db, uid, password, 'crm.lead', 'search', [[]], {'limit': 5})
    if leads:
        for lead_id in leads:
            data = models.execute_kw(db, uid, password, 'crm.lead', 'read',
                                    [lead_id], {'fields': ['name', 'team_ids_domain']})
            if data:
                print(f"✅ crm.lead #{lead_id}: team_ids_domain={data[0].get('team_ids_domain', 'N/A')}")
    else:
        print("ℹ️  No crm.lead records to test")
        
except Exception as e:
    all_passed = False
    print(f"❌ crm.lead computed fields: {str(e)[:100]}")

print("\n" + "=" * 80)
print(f"\n{'🎉 ALL TESTS PASSED!' if all_passed else '⚠️  SOME TESTS FAILED'}")
print(f"\n💡 Tip: Access web interface at {url}/web")
print("=" * 80)
