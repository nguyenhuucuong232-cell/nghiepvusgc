#!/usr/bin/env python3
"""
Script to create 3 environmental monitoring companies in Odoo 19
"""

import xmlrpc.client

# Odoo connection parameters
url = 'http://localhost:10019'
db = 'odoo19'
username = 'admin'
password = 'admin'

# Connect to Odoo
common = xmlrpc.client.ServerProxy('{}/xmlrpc/2/common'.format(url))
uid = common.authenticate(db, username, password, {})
models = xmlrpc.client.ServerProxy('{}/xmlrpc/2/object'.format(url))

print(f"Connected to Odoo as user ID: {uid}")

# Company data - only using validated fields
companies = [
    {
        'name': 'Công ty Cổ phần Dịch vụ Công nghệ Sài Gòn',
        'street': '123 Nguyễn Văn Linh, Phường Tân Phú, Quận 7',
        'city': 'TP. Hồ Chí Minh',
        'zip': '700000',
        'country_id': 'base.vn',  # Vietnam
        'phone': '+84 28 3779 8888',
        'email': 'info@sgc.vn',
        'website': 'https://www.sgc.vn',
        'vat': '0315123456',
        'company_registry': '0315123456',
    },
    {
        'name': 'Công ty An toàn Sức khỏe Nam Việt',
        'street': '456 Đường Láng, Phường Láng Thượng, Quận Đống Đa',
        'city': 'Hà Nội',
        'zip': '100000',
        'country_id': 'base.vn',
        'phone': '+84 24 3514 9999',
        'email': 'contact@namviet.com.vn',
        'website': 'https://www.namviet.com.vn',
        'vat': '0108234567',
        'company_registry': '0108234567',
    },
    {
        'name': 'Công ty TNHH Giám sát Môi trường Việt',
        'street': '789 Trần Hưng Đạo, Phường 1, Quận 5',
        'city': 'TP. Hồ Chí Minh',
        'zip': '700000',
        'country_id': 'base.vn',
        'phone': '+84 28 3855 7777',
        'email': 'info@vmc.com.vn',
        'website': 'https://www.vmc.com.vn',
        'vat': '0315987654',
        'company_registry': '0315987654',
    }
]

# Company info for display
company_info = {
    'Công ty Cổ phần Dịch vụ Công nghệ Sài Gòn': {
        'english': 'Saigon Technology Service Joint Stock Company',
        'short': 'SGC',
        'mobile': '+84 901 234 567',
    },
    'Công ty An toàn Sức khỏe Nam Việt': {
        'english': 'Nam Viet Occupational Health & Safety Co., Ltd',
        'short': 'NV',
        'mobile': '+84 912 345 678',
    },
    'Công ty TNHH Giám sát Môi trường Việt': {
        'english': 'Vietnam Environmental Monitoring Co., Ltd',
        'short': 'VMC',
        'mobile': '+84 903 456 789',
    }
}

# Get Vietnam country ID
vietnam_id = models.execute_kw(db, uid, password, 'res.country', 'search', [[('code', '=', 'VN')]])
if not vietnam_id:
    print("ERROR: Vietnam country not found!")
    exit(1)

vietnam_id = vietnam_id[0]
print(f"Vietnam country ID: {vietnam_id}")

# Get VND currency ID
vnd_id = models.execute_kw(db, uid, password, 'res.currency', 'search', [[('name', '=', 'VND')]])
if vnd_id:
    vnd_id = vnd_id[0]
    print(f"VND currency ID: {vnd_id}")
else:
    print("WARNING: VND currency not found, will use default")
    vnd_id = False

created_companies = []

for company_data in companies:
    # Replace country_id string with actual ID
    company_data['country_id'] = vietnam_id
    
    # Add currency if found
    if vnd_id:
        company_data['currency_id'] = vnd_id
    
    # Check if company already exists
    existing = models.execute_kw(
        db, uid, password,
        'res.company', 'search',
        [[('name', '=', company_data['name'])]]
    )
    
    if existing:
        print(f"\n⚠️  Company '{company_data['name']}' already exists (ID: {existing[0]})")
        created_companies.append(existing[0])
        continue
    
    # Create company
    try:
        company_id = models.execute_kw(
            db, uid, password,
            'res.company', 'create',
            [company_data]
        )
        created_companies.append(company_id)
        info = company_info[company_data['name']]
        print(f"\n✅ Created: {company_data['name']}")
        print(f"   English: {info['english']}")
        print(f"   Short name: {info['short']}")
        print(f"   ID: {company_id}")
        print(f"   Address: {company_data['street']}, {company_data['city']}")
        print(f"   Phone: {company_data['phone']} | Mobile: {info['mobile']}")
        print(f"   Email: {company_data['email']}")
        print(f"   Website: {company_data['website']}")
        print(f"   Tax ID: {company_data['vat']}")
    except Exception as e:
        print(f"\n❌ Error creating {company_data['name']}: {e}")

print("\n" + "="*60)
print("SUMMARY")
print("="*60)
print(f"Total companies created/verified: {len(created_companies)}")
print(f"Company IDs: {created_companies}")

# Grant admin user access to all companies
if created_companies:
    try:
        # Get admin user
        admin_user = models.execute_kw(
            db, uid, password,
            'res.users', 'search_read',
            [[('id', '=', uid)]],
            {'fields': ['company_ids', 'company_id']}
        )[0]
        
        current_companies = admin_user['company_ids']
        all_companies = list(set(current_companies + created_companies))
        
        # Update admin user with all companies
        models.execute_kw(
            db, uid, password,
            'res.users', 'write',
            [[uid], {'company_ids': [(6, 0, all_companies)]}]
        )
        print(f"\n✅ Granted admin user access to all {len(all_companies)} companies")
        
    except Exception as e:
        print(f"\n⚠️  Warning: Could not grant user access: {e}")

print("\n🎉 Done! You can now switch between companies in Odoo.")
print("   Go to: Top right menu → Switch Company")
