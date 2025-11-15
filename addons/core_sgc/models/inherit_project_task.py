from odoo import models, fields, api


class InheritProjectTask(models.Model):
    _inherit = 'project.task'

    customer_code = fields.Char(related='partner_id.customer_code', string='Customer Code')

    stage_project_id = fields.Many2one('project.project.stage', string='Stage project', related='project_id.stage_id', readonly=True)
    address = fields.Char(string='Address', related='partner_id.street')
