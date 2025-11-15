#!/bin/bash
# Script kiểm tra trạng thái thuế Việt Nam sau khi setup

echo "=========================================="
echo "KIỂM TRA THUẾ VIỆT NAM - ODOO 19"
echo "=========================================="

# Kiểm tra module l10n_vn
echo "📦 Kiểm tra module l10n_vn..."
docker compose -f /home/sgc/odoo-19-docker-compose/docker-compose.yml exec -T odoo19 python3 -c "
import sys
sys.path.insert(0, '/usr/lib/python3/dist-packages')
import odoo
from odoo.tools import config
config.parse_config(['--config=/etc/odoo/odoo.conf'])
from odoo.modules.registry import Registry
reg = Registry('odoo19')
with reg.cursor() as cr:
    from odoo.api import Environment, SUPERUSER_ID
    env = Environment(cr, SUPERUSER_ID, {})
    vn_module = env['ir.module.module'].search([('name', '=', 'l10n_vn')])
    print(f'l10n_vn: {vn_module.state if vn_module else \"NOT FOUND\"}')
"

# Kiểm tra chart of accounts
echo ""
echo "📊 Kiểm tra Chart of Accounts Việt Nam..."
docker compose -f /home/sgc/odoo-19-docker-compose/docker-compose.yml exec -T odoo19 python3 -c "
import sys
sys.path.insert(0, '/usr/lib/python3/dist-packages')
import odoo
from odoo.tools import config
config.parse_config(['--config=/etc/odoo/odoo.conf'])
from odoo.modules.registry import Registry
reg = Registry('odoo19')
with reg.cursor() as cr:
    from odoo.api import Environment, SUPERUSER_ID
    env = Environment(cr, SUPERUSER_ID, {})
    company = env['res.company'].browse(1)
    vn_coa = env['account.account'].search([('company_id', '=', company.id), ('country_id.code', '=', 'VN')], limit=5)
    print(f'Vietnam accounts found: {len(vn_coa)}')
    for acc in vn_coa:
        print(f'  - {acc.code}: {acc.name}')
"

# Kiểm tra thuế Việt Nam
echo ""
echo "💰 Kiểm tra thuế Việt Nam..."
docker compose -f /home/sgc/odoo-19-docker-compose/docker-compose.yml exec -T odoo19 python3 -c "
import sys
sys.path.insert(0, '/usr/lib/python3/dist-packages')
import odoo
from odoo.tools import config
config.parse_config(['--config=/etc/odoo/odoo.conf'])
from odoo.modules.registry import Registry
reg = Registry('odoo19')
with reg.cursor() as cr:
    from odoo.api import Environment, SUPERUSER_ID
    env = Environment(cr, SUPERUSER_ID, {})
    company = env['res.company'].browse(1)
    vn_taxes = env['account.tax'].search([('company_id', '=', company.id), ('country_id.code', '=', 'VN')])
    print(f'Vietnam taxes found: {len(vn_taxes)}')
    for tax in vn_taxes[:10]:
        print(f'  - {tax.name}: {tax.amount}% ({tax.type_tax_use})')
"

echo ""
echo "=========================================="
echo "✅ HOÀN THÀNH KIỂM TRA"
echo "=========================================="
echo ""
echo "📋 HƯỚNG DẪN TIẾP THEO:"
echo "1. Truy cập http://100.122.93.102:10019"
echo "2. Vào Accounting > Accounting > Taxes để xem thuế"
echo "3. Vào Accounting > Accounting > Chart of Accounts để xem tài khoản"
echo "4. Cấu hình thuế cho sản phẩm nếu cần"