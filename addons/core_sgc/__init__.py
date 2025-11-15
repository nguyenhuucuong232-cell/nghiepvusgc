# -*- coding: utf-8 -*-

from . import models
from . import report
from . import wizard
from odoo import api, SUPERUSER_ID
import logging

logging.basicConfig(filename='example.log', level=logging.INFO)

def _sale_post_init(cr, registry):
    env = api.Environment(cr, SUPERUSER_ID, {})
    seq_id = env.ref('sale.seq_sale_order', raise_if_not_found=False)
    if seq_id:
        seq_id.write({
            'active': False
        })
        logging.info("====>>>SO: Update original sequence !!!!!")

def uninstall_hook(cr, registry):
    env = api.Environment(cr, SUPERUSER_ID, {})
    seq_id = env.ref('sale.seq_sale_order', raise_if_not_found=False)
    if seq_id:
        seq_id.write({
            'active': True
        })
        logging.info("====>>>SO: Update original sequence !!!!!")
