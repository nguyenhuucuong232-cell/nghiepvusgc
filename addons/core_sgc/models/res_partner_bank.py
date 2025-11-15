# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo import api, fields, models, _

class ResPartnerBank(models.Model):
    _inherit = "res.partner.bank"

    branch = fields.Char('Branch')
    customer_code = fields.Char('Customer Code', related="partner_id.customer_code")