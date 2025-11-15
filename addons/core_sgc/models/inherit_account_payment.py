from odoo import models, fields, api

class InheritAccountPayment(models.Model):
    _inherit = 'account.payment'

    customer_code = fields.Char(related='partner_id.customer_code', string='Customer Code')