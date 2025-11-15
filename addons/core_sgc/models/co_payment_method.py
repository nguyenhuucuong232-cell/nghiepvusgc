from odoo import fields, models, api


class PaymentMethod(models.Model):
    _name = 'co.payment.method'
    _description = 'Payment Method'

    name = fields.Char(string='Name', required=True)
    type = fields.Selection([
        ('cash', 'Cash'),
        ('transfer', 'Transfer'),
        ('cast_transfer', 'Cash or transfer')
    ], string="Payment method", default='transfer', required=True)
    active = fields.Boolean(string='Active', default=True, required=True)
