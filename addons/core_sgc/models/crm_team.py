# -*- coding: utf-8 -*-
from odoo import api, fields, models, _, Command


class CrmTeam(models.Model):
    _inherit = 'crm.team'

    department_manager_id = fields.Many2one('res.users', string='Department Manager', check_company=True, compute="_compute_department_manager", store=True)


    @api.depends('user_id')
    def _compute_department_manager(self):
        for team in self:
            team.department_manager_id = False
            if team.user_id:
                area_id = self.env['crm.area'].search([
                    ('leader_ids', 'in', team.user_id.ids),
                    ('director_id', '!=', False)
                ], limit=1)

                if area_id:
                    team.department_manager_id = area_id.director_id
