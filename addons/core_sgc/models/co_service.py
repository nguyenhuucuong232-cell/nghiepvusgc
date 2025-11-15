# -*- coding: utf-8 -*-
from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class CoService(models.Model):
    _name = 'co.service'
    _description = 'Service (minimal model to satisfy references)'

    name = fields.Char('Name', required=True)
    code = fields.Char('Code')
    description = fields.Text('Description')
    product_id = fields.Many2one('product.product', string='Related product')

    @api.constrains('name')
    def _check_name_unique(self):
        for rec in self:
            if rec.name:
                exists = self.search([('name', '=', rec.name), ('id', '!=', rec.id)])
                if exists:
                    raise ValidationError(_('Service name must be unique'))
