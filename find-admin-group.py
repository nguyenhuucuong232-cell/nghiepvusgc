#!/usr/bin/env python3
"""Tìm admin group"""
import xmlrpc.client

url = "http://localhost:10019"
db = "odoo19"
username = "admin"
password = "admin"

common = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/common')
uid = common.authenticate(db, username, password, {})

models = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/object')

# Tìm các group liên quan đến admin
groups = models.execute_kw(db, uid, password,
    'res.groups', 'search_read',
    [[['category_id.name', '=', 'Administration']]],
    {'fields': ['name', 'category_id']})

print("Các group Administration:")
for g in groups:
    print(f"  - {g['name']} (ID: {g['id']})")
