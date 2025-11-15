from odoo import models, fields, api

class CalendarEvent(models.Model):
    _inherit = 'calendar.event'

    customer_code = fields.Char(related='partner_ids.customer_code', string='Customer Code')