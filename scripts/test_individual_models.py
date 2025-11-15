#!/usr/bin/env python3
import xmlrpc.client
import traceback

url = "http://localhost:10019"
db = "odoo19"
username = "admin"
password = "admin"

common = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/common')
uid = common.authenticate(db, username, password, {})

models = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/object')

# List các models trong sgc_core từ __init__.py
model_list = [
    'sale.order', 'sale.order.line', 'sale.order.template',
    'res.partner', 'res.company', 'res.users', 'product.template',
    'contract.form', 'ir.model.data', 'signed.contract',
    'mail.template', 'mail.thread', 'res.partner.bank', 'account.tax',
    'contract.type', 'handover.form', 'handover.document',
    'acceptance.minute', 'recommend.payment', 'sampling.record',
    'crm.area', 'crm.lead', 'account.move', 'sale.report',
    'mail.activity', 'mail.message', 'res.config.settings', 'crm.team',
    'calendar.event', 'purchase.order', 'stock.picking',
    'project.project', 'project.task', 'account.payment',
    'co.payment.method', 'co.contract.overdue.reason'
]

print("Testing model field access...")
for model_name in model_list:
    try:
        # Test fields_get - trigger field resolution
        result = models.execute_kw(db, uid, password, model_name, 'fields_get', [[]])
        print(f"✅ {model_name}: {len(result)} fields")
    except Exception as e:
        error_msg = str(e)
        if "KeyError" in error_msg or "None" in error_msg:
            print(f"❌ {model_name}: KeyError detected!")
            traceback.print_exc()
            print("\n" + "="*60 + "\n")
        else:
            print(f"⚠️  {model_name}: {error_msg[:100]}")
