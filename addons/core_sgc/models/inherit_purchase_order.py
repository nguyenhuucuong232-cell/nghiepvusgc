from odoo import models, fields, api

class InheritPurchaseOrder(models.Model):
    _inherit = 'purchase.order'

    customer_code = fields.Char(related='partner_id.customer_code', string='Customer Code')