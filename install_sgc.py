#!/usr/bin/env python3
import sys
import os
sys.path.insert(0, '/mnt/extra-addons')

import odoo
from odoo.tools import config
config.parse_config(['--config=/etc/odoo/odoo.conf'])

from odoo.api import Environment
from odoo import SUPERUSER_ID

db_name = 'odoo19'

try:
    # Sử dụng cách import đúng cho Odoo 19
    from odoo.modules.registry import Registry
    registry = Registry(db_name)

    with registry.cursor() as cr:
        env = Environment(cr, SUPERUSER_ID, {})

        # Tìm module sgc_management_core
        module = env['ir.module.module'].search([('name', '=', 'sgc_management_core')])
        if module:
            print(f"Found module: {module.name}, state: {module.state}")
            if module.state == 'uninstalled':
                print("Installing module...")
                module.button_install()
                print("Module installation initiated")
            else:
                print("Module already installed")
        else:
            print("Module not found")

        cr.commit()

except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()