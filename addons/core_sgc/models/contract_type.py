# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class ContractType(models.Model):
    _name = 'contract.type'
    _inherit = ['portal.mixin', 'mail.thread', 'mail.activity.mixin']
    _rec_name = 'contract_type'
    _description = "Contract Type"

    active = fields.Boolean(default=True)
    contract_type = fields.Char('Contract Type')
    short_name = fields.Char('Short Name')
    explanation = fields.Text('Explanation of contract types')

    @api.constrains('contract_type')
    def _check_contract_type_unique(self):
        for rec in self:
            if rec.contract_type:
                exists = self.search([('contract_type', '=', rec.contract_type), ('id', '!=', rec.id)])
                if exists:
                    raise ValidationError(_('Contract type must be unique!'))

    @api.constrains('short_name')
    def _check_short_name_unique(self):
        for rec in self:
            if rec.short_name:
                exists = self.search([('short_name', '=', rec.short_name), ('id', '!=', rec.id)])
                if exists:
                    raise ValidationError(_('Short Name must be unique!'))

    