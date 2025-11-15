#!/usr/bin/env python3
"""
Install core_sgc module via XML-RPC on local Odoo instance.
"""
import xmlrpc.client
import sys

url = 'http://localhost:10019'
# Default DB in this compose is 'postgres' (see docker-compose.yml)
db = 'postgres'
username = 'admin'
# admin password from etc/odoo.conf
password = 'admin123'

common = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/common')
uid = common.authenticate(db, username, password, {})
if not uid:
    print('Authentication failed')
    sys.exit(1)
print('Authenticated as uid', uid)
models = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/object')

# Try to update app list
try:
    print('Updating module list...')
    res = models.execute_kw(db, uid, password, 'ir.module.module', 'update_list', [])
    print('update_list result:', res)
except Exception as e:
    print('update_list failed:', e)

# Search for module
module_name = 'core_sgc'
print(f"Searching for module '{module_name}'...")
mods = models.execute_kw(db, uid, password, 'ir.module.module', 'search_read', [[('name', '=', module_name)]], {'fields': ['id', 'name', 'state']})
print('search_read result:', mods)
if not mods:
    print('Module not found after update. Try updating apps list from UI or check addons path mounts.')
    sys.exit(2)
module = mods[0]
mid = module['id']
print('Module id:', mid, 'state:', module.get('state'))

# If not installed, install
try:
    print('Installing module...')
    models.execute_kw(db, uid, password, 'ir.module.module', 'button_immediate_install', [[mid]])
    print('Install command sent.')
except Exception as e:
    print('Installation failed:', e)
    sys.exit(3)

# Verify install
mods = models.execute_kw(db, uid, password, 'ir.module.module', 'search_read', [[('id', '=', mid)]], {'fields': ['id', 'name', 'state']})
print('After install:', mods)
print('Done')
