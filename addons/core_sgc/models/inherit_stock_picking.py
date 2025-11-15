from odoo import models, fields, api

class InheritStockPicking(models.Model):
    _inherit = 'stock.picking'

    customer_code = fields.Char(related='partner_id.customer_code', string='Customer Code')