#!/usr/bin/env python3
"""Test integration between sgc_core and co_service_management modules"""
import xmlrpc.client
import traceback

url = "http://localhost:10019"
db = "odoo19"
username = "admin"
password = "admin"

print("=" * 80)
print("🧪 TEST INTEGRATION: SGC_CORE + CO_SERVICE_MANAGEMENT")
print("=" * 80)

try:
    # Connect
    common = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/common')
    uid = common.authenticate(db, username, password, {})
    models = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/object')
    
    print(f"✅ Connected! UID: {uid}\n")
    
    # Test 1: Check both modules installed
    print("📋 1. CHECK MODULE STATUS")
    print("-" * 40)
    
    for module_name in ['sgc_core', 'co_service_management']:
        mod = models.execute_kw(db, uid, password, 'ir.module.module', 'search_read',
                               [[['name', '=', module_name]]], {'fields': ['name', 'state']})
        if mod:
            print(f"✅ {module_name}: {mod[0]['state']}")
        else:
            print(f"❌ {module_name}: NOT FOUND")
    
    print()
    
    # Test 2: Test co.service models
    print("📋 2. TEST CO.SERVICE MODELS")
    print("-" * 40)
    
    co_service_models = ['co.service', 'co.service.line']
    for model_name in co_service_models:
        try:
            fields = models.execute_kw(db, uid, password, model_name, 'fields_get', [[]])
            records = models.execute_kw(db, uid, password, model_name, 'search', [[]])
            print(f"✅ {model_name}: {len(fields)} fields, {len(records)} records")
        except Exception as e:
            print(f"❌ {model_name}: {str(e)[:100]}")
    
    print()
    
    # Test 3: Create a service
    print("📋 3. CREATE TEST SERVICE")
    print("-" * 40)
    
    try:
        service_id = models.execute_kw(db, uid, password, 'co.service', 'create', [{
            'name': 'Test Integration Service',
            'description': 'Service for testing integration',
            'active': True
        }])
        print(f"✅ Created service #{service_id}")
        
        # Test creating service line with product
        products = models.execute_kw(db, uid, password, 'product.product', 'search', 
                                    [[('sale_ok', '=', True)]], {'limit': 1})
        if products:
            line_id = models.execute_kw(db, uid, password, 'co.service.line', 'create', [{
                'service_id': service_id,
                'product_id': products[0],
                'method': 'Test Method',
                'note': 'Test integration',
                'price': 100.0
            }])
            print(f"✅ Created service line #{line_id}")
        else:
            print("⚠️  No products available for service line")
    
    except Exception as e:
        print(f"❌ Error creating service: {str(e)[:150]}")
    
    print()
    
    # Test 4: Test sale.order with service integration
    print("📋 4. TEST SALE ORDER WITH SERVICE")
    print("-" * 40)
    
    try:
        # Create sale order
        partners = models.execute_kw(db, uid, password, 'res.partner', 'search', 
                                    [[('is_company', '=', True)]], {'limit': 1})
        if partners:
            order_id = models.execute_kw(db, uid, password, 'sale.order', 'create', [{
                'partner_id': partners[0],
            }])
            print(f"✅ Created sale order #{order_id}")
            
            # Read computed fields from sgc_core + co_service
            order_data = models.execute_kw(db, uid, password, 'sale.order', 'read',
                                         [order_id], {'fields': ['name', 'service_ids', 'team_ids_domain']})
            if order_data:
                data = order_data[0]
                print(f"   📊 Name: {data['name']}")
                print(f"   📊 service_ids (co_service): {data.get('service_ids', 'N/A')}")
                print(f"   📊 team_ids_domain (sgc_core): {data.get('team_ids_domain', 'N/A')}")
        else:
            print("⚠️  No partners available")
            
    except Exception as e:
        print(f"❌ Error with sale order: {str(e)[:150]}")
    
    print()
    
    # Test 5: Test acceptance.minute.detail with service_id
    print("📋 5. TEST ACCEPTANCE MINUTE WITH SERVICE_ID")
    print("-" * 40)
    
    try:
        # Check if service_id field exists in acceptance.minute.detail
        fields = models.execute_kw(db, uid, password, 'acceptance.minute.detail', 'fields_get', 
                                  [['service_id']])
        if 'service_id' in fields:
            print("✅ service_id field exists in acceptance.minute.detail")
            print(f"   📊 Field type: {fields['service_id'].get('type', 'unknown')}")
            print(f"   📊 Field relation: {fields['service_id'].get('relation', 'N/A')}")
        else:
            print("❌ service_id field NOT FOUND in acceptance.minute.detail")
            
    except Exception as e:
        print(f"❌ Error checking service_id field: {str(e)[:150]}")
    
    print()
    
    # Test 6: Check field conflicts
    print("📋 6. CHECK FIELD CONFLICTS")
    print("-" * 40)
    
    conflict_models = [
        'sale.order.template.line',  # Both have frequency field
        'sale.order.line',           # Both extend this
        'account.move.line'          # Both extend this
    ]
    
    for model_name in conflict_models:
        try:
            fields = models.execute_kw(db, uid, password, model_name, 'fields_get', [[]])
            
            # Check for potential conflicts
            service_fields = [f for f in fields.keys() if 'service' in f.lower()]
            frequency_fields = [f for f in fields.keys() if 'frequency' in f.lower()]
            
            print(f"✅ {model_name}:")
            print(f"   📊 Service-related fields: {service_fields}")
            print(f"   📊 Frequency-related fields: {frequency_fields}")
            
        except Exception as e:
            print(f"❌ {model_name}: {str(e)[:100]}")
    
    print()
    print("=" * 80)
    print("✅ INTEGRATION TEST COMPLETED!")
    print("=" * 80)
    
except Exception as e:
    print(f"❌ FATAL ERROR: {str(e)}")
    traceback.print_exc()