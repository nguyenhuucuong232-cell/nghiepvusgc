from odoo import fields, models, api


class ContractOverdueReason(models.Model):
    _name = 'co.contract.overdue.reason'
    _description = 'Contract Overdue Reason'

    name = fields.Char(string='Reason', required=True)
