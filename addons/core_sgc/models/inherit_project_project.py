from odoo import models, fields, api

class InheritProjectProject(models.Model):
    _inherit = 'project.project'

    customer_code = fields.Char(related='partner_id.customer_code', string='Customer Code')
    signed_contract_id = fields.Many2one('signed.contract',string='Signed Contract')
    date_start = fields.Date(string='Start Date', default=lambda self: fields.Date.context_today(self), index=True,
                             store=True, readonly=False)
    date = fields.Date(string='Expiration Date', index=True, compute="compute_date",
                       help="Date on which this project ends. The timeframe defined on the project is taken into account when viewing its planning.")

    @api.depends('signed_contract_id.end_date')
    def compute_date(self):
        for project in self:
            project.date = project.signed_contract_id.end_date