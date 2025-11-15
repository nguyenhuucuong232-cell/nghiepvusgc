#!/usr/bin/env python3
import sys
import os
sys.path.insert(0, '/usr/lib/python3/dist-packages')

import odoo
from odoo.tools import config
from odoo.api import Environment, SUPERUSER_ID

# Load config
config.parse_config(['--config=/etc/odoo/odoo.conf'])
db_name = 'odoo19'

# Initialize Odoo
odoo.registry(db_name)
with odoo.api.Environment.manage():
    registry = odoo.registry(db_name)
    with registry.cursor() as cr:
        env = Environment(cr, SUPERUSER_ID, {})

        print("=== CHECKING VIETNAM TAX CONFIGURATION ===")

        # Check localization modules
        vn_modules = env['ir.module.module'].search([
            ('name', 'ilike', 'l10n_vn'),
            ('state', 'in', ['installed', 'to install', 'to upgrade'])
        ])

        print(f"\nVietnam Localization Modules ({len(vn_modules)}):")
        for module in vn_modules:
            print(f"  - {module.name}: {module.state}")

        # Check company country
        company = env['res.company'].browse(1)
        print(f"\nCompany Country: {company.country_id.name} ({company.country_id.code})")

        # Check tax groups
        tax_groups = env['account.tax.group'].search([('country_id.code', '=', 'VN')])
        print(f"\nVietnam Tax Groups ({len(tax_groups)}):")
        for group in tax_groups:
            print(f"  - {group.name}")

        # Check taxes
        taxes = env['account.tax'].search([('country_id.code', '=', 'VN')])
        print(f"\nVietnam Taxes ({len(taxes)}):")
        for tax in taxes[:10]:
            print(f"  - {tax.name}: {tax.amount}% ({tax.type_tax_use})")

        # Check if l10n_vn is installed
        l10n_vn = env['ir.module.module'].search([('name', '=', 'l10n_vn')])
        if l10n_vn:
            print(f"\n=== l10n_vn MODULE STATUS ===")
            print(f"State: {l10n_vn.state}")
            if l10n_vn.state != 'installed':
                print("Module chưa được cài đặt. Cần cài đặt l10n_vn trước.")
            else:
                print("Module đã được cài đặt.")
        else:
            print("\nModule l10n_vn không tìm thấy trong hệ thống.")

        print("\n=== RECOMMENDED ACTIONS ===")
        if not l10n_vn or l10n_vn.state != 'installed':
            print("1. Cài đặt module l10n_vn")
        if len(tax_groups) == 0:
            print("2. Cài đặt chart of accounts Việt Nam")
        if len(taxes) == 0:
            print("3. Tạo các loại thuế Việt Nam cơ bản")