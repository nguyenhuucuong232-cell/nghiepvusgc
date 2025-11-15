# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo import api, fields, models, _
from odoo.tools import float_round, groupby
import datetime

class ContractForm(models.Model):
    _name = 'contract.form'
    _inherit = ['portal.mixin', 'mail.thread', 'mail.activity.mixin']
    _rec_name = 'name_sample'
    _description = 'Contract From'

    active = fields.Boolean(default=True)
    name_sample = fields.Char('Name Sample')
    last_adjustment_date = fields.Datetime('Last adjustment date',readonly=True, default=datetime.datetime.now(),copy=False)
    textual_basis = fields.Text('Textual basis')
    terms = fields.Text('Terms')
    history_contract_form_ids = fields.One2many('history.contract.form','contract_form_id',string='History Adjust')
    contract_type_id = fields.Many2one('contract.type', 'Contract Type', required=True)

    product_of_contract = fields.Text(string="Product of Contract")
    contract_quality =  fields.Text(string="Contract Quality")
    formality_contract = fields.Text(string="Formality Contract")

    explain = fields.Text("Explain")

    def write(self,vals):

        res = super(ContractForm,self).write(vals)

        field_change = ''
        for k,v in vals.items():
            if k == 'name_sample':
                field_change += len(field_change) > 0 and ', ' + _('Name Sample') or _('Name Sample')
            if k == 'textual_basis':
                field_change += len(field_change) > 0 and ', ' + _('Textual basis') or _('Textual basis')
            if k == 'terms':
                field_change += len(field_change) > 0 and ', ' + _('Terms') or _('Terms')
            if k == 'contract_type_id':
                field_change += len(field_change) > 0 and ', ' + _('Contract Type') or _('Contract Type')
        for rec in self:
            if not 'history_contract_form_ids' in vals:
                history_val = {
                    'performer_id': self.env.user.id,
                    'implementation_date': datetime.datetime.now(),
                    'field_adjust': field_change
                }
                rec.history_contract_form_ids = [(0,0,history_val)]
        return res

class HistoryContractForm(models.Model):
    _name = 'history.contract.form'
    _description = 'hcf'

    contract_form_id = fields.Many2one('contract.form')
    performer_id = fields.Many2one('res.users','Performer')
    implementation_date = fields.Datetime('Implementation date')
    field_adjust = fields.Char('Adjust Field')