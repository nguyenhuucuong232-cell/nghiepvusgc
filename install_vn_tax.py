#!/usr/bin/env python3
"""
Script để cài đặt cấu hình thuế Việt Nam cho Odoo
Chạy script này trong container Odoo
"""

import sys
import os
sys.path.insert(0, '/usr/lib/python3/dist-packages')

def install_vietnam_tax():
    try:
        import odoo
        from odoo.tools import config
        from odoo.api import Environment, SUPERUSER_ID

        # Load config
        config.parse_config(['--config=/etc/odoo/odoo.conf'])
        db_name = 'odoo19'

        print("🚀 Bắt đầu cài đặt thuế Việt Nam...")

        # Initialize Odoo
        from odoo.modules.registry import Registry
        registry = Registry(db_name)
        with registry.cursor() as cr:
            env = Environment(cr, SUPERUSER_ID, {})

                # 1. Kiểm tra và cài đặt module l10n_vn
                l10n_vn_module = env['ir.module.module'].search([('name', '=', 'l10n_vn')])
                if l10n_vn_module:
                    if l10n_vn_module.state != 'installed':
                        print("📦 Cài đặt module l10n_vn...")
                        l10n_vn_module.button_install()
                        print("✅ Module l10n_vn đã được cài đặt")
                    else:
                        print("✅ Module l10n_vn đã được cài đặt")
                else:
                    print("❌ Không tìm thấy module l10n_vn")
                    return

                # 2. Thiết lập quốc gia Việt Nam cho công ty
                company = env['res.company'].browse(1)
                vn_country = env['res.country'].search([('code', '=', 'VN')])
                if vn_country and company.country_id != vn_country:
                    company.country_id = vn_country.id
                    print("🇻🇳 Đã thiết lập quốc gia Việt Nam cho công ty")

                # 3. Tạo chart of accounts Việt Nam
                vn_coa = env['account.chart.template'].search([('country_id.code', '=', 'VN')])
                if vn_coa:
                    print(f"📊 Tìm thấy Chart of Accounts Việt Nam: {vn_coa.name}")
                    # Kiểm tra xem đã có chart of accounts chưa
                    existing_coa = env['account.account'].search([('company_id', '=', company.id)], limit=1)
                    if not existing_coa:
                        print("⚙️  Đang tạo Chart of Accounts Việt Nam...")
                        wizard = env['wizard.multi.charts.accounts'].create({
                            'company_id': company.id,
                            'chart_template_id': vn_coa.id,
                            'code_digits': 6,
                            'transfer_account_id': False,
                            'currency_id': env['res.currency'].search([('name', '=', 'VND')]).id,
                        })
                        wizard.execute()
                        print("✅ Đã tạo Chart of Accounts Việt Nam")
                    else:
                        print("✅ Chart of Accounts đã tồn tại")
                else:
                    print("❌ Không tìm thấy Chart of Accounts Việt Nam")

                # 4. Tạo các loại thuế Việt Nam cơ bản
                print("💰 Tạo các loại thuế Việt Nam...")

                # Thuế GTGT 0%
                tax_0 = env['account.tax'].search([
                    ('name', '=', 'Thuế GTGT 0%'),
                    ('company_id', '=', company.id)
                ])
                if not tax_0:
                    tax_0 = env['account.tax'].create({
                        'name': 'Thuế GTGT 0%',
                        'type_tax_use': 'sale',
                        'amount_type': 'percent',
                        'amount': 0.0,
                        'country_id': vn_country.id,
                        'company_id': company.id,
                        'tax_group_id': env['account.tax.group'].search([('country_id.code', '=', 'VN')], limit=1).id,
                    })
                    print("✅ Đã tạo thuế GTGT 0%")

                # Thuế GTGT 5%
                tax_5 = env['account.tax'].search([
                    ('name', '=', 'Thuế GTGT 5%'),
                    ('company_id', '=', company.id)
                ])
                if not tax_5:
                    tax_5 = env['account.tax'].create({
                        'name': 'Thuế GTGT 5%',
                        'type_tax_use': 'sale',
                        'amount_type': 'percent',
                        'amount': 5.0,
                        'country_id': vn_country.id,
                        'company_id': company.id,
                        'tax_group_id': env['account.tax.group'].search([('country_id.code', '=', 'VN')], limit=1).id,
                    })
                    print("✅ Đã tạo thuế GTGT 5%")

                # Thuế GTGT 8%
                tax_8 = env['account.tax'].search([
                    ('name', '=', 'Thuế GTGT 8%'),
                    ('company_id', '=', company.id)
                ])
                if not tax_8:
                    tax_8 = env['account.tax'].create({
                        'name': 'Thuế GTGT 8%',
                        'type_tax_use': 'sale',
                        'amount_type': 'percent',
                        'amount': 8.0,
                        'country_id': vn_country.id,
                        'company_id': company.id,
                        'tax_group_id': env['account.tax.group'].search([('country_id.code', '=', 'VN')], limit=1).id,
                    })
                    print("✅ Đã tạo thuế GTGT 8%")

                # Thuế GTGT 10%
                tax_10 = env['account.tax'].search([
                    ('name', '=', 'Thuế GTGT 10%'),
                    ('company_id', '=', company.id)
                ])
                if not tax_10:
                    tax_10 = env['account.tax'].create({
                        'name': 'Thuế GTGT 10%',
                        'type_tax_use': 'sale',
                        'amount_type': 'percent',
                        'amount': 10.0,
                        'country_id': vn_country.id,
                        'company_id': company.id,
                        'tax_group_id': env['account.tax.group'].search([('country_id.code', '=', 'VN')], limit=1).id,
                    })
                    print("✅ Đã tạo thuế GTGT 10%")

                # Thuế nhập khẩu 0%
                import_tax_0 = env['account.tax'].search([
                    ('name', '=', 'Thuế NK 0%'),
                    ('company_id', '=', company.id)
                ])
                if not import_tax_0:
                    import_tax_0 = env['account.tax'].create({
                        'name': 'Thuế NK 0%',
                        'type_tax_use': 'purchase',
                        'amount_type': 'percent',
                        'amount': 0.0,
                        'country_id': vn_country.id,
                        'company_id': company.id,
                        'tax_group_id': env['account.tax.group'].search([('country_id.code', '=', 'VN')], limit=1).id,
                    })
                    print("✅ Đã tạo thuế NK 0%")

                # Thuế TNCN 5%
                income_tax_5 = env['account.tax'].search([
                    ('name', '=', 'Thuế TNCN 5%'),
                    ('company_id', '=', company.id)
                ])
                if not income_tax_5:
                    income_tax_5 = env['account.tax'].create({
                        'name': 'Thuế TNCN 5%',
                        'type_tax_use': 'none',
                        'amount_type': 'percent',
                        'amount': 5.0,
                        'country_id': vn_country.id,
                        'company_id': company.id,
                        'tax_group_id': env['account.tax.group'].search([('country_id.code', '=', 'VN')], limit=1).id,
                    })
                    print("✅ Đã tạo thuế TNCN 5%")

                print("🎉 Hoàn thành cài đặt thuế Việt Nam!")
                print("\n📋 Các loại thuế đã tạo:")
                all_vn_taxes = env['account.tax'].search([
                    ('country_id.code', '=', 'VN'),
                    ('company_id', '=', company.id)
                ])
                for tax in all_vn_taxes:
                    print(f"  - {tax.name}: {tax.amount}%")

    except Exception as e:
        print(f"❌ Lỗi: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    install_vietnam_tax()