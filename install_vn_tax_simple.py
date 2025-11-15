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

        # Initialize Odoo - thử cách khác
        from odoo.modules import registry
        reg = registry.Registry(db_name)
        with reg.cursor() as cr:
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

            print("🎉 Hoàn thành cài đặt cơ bản thuế Việt Nam!")

    except Exception as e:
        print(f"❌ Lỗi: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    install_vietnam_tax()