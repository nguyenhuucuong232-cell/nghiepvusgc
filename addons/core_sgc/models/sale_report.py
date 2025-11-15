# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo import fields, models


class SaleReport(models.Model):
    _inherit = "sale.report"

    team_leader_id = fields.Many2one('res.users','Team Leader', readonly=True)
    crm_area_id = fields.Many2one('crm.area', 'Area', readonly=True)
    area_director_id = fields.Many2one('res.users', 'Department Manager', readonly=True)

    def _select_additional_fields(self):
        res = super()._select_additional_fields()
        res['team_leader_id'] = "s.team_leader_id"
        res['crm_area_id'] = "s.crm_area_id"
        res['area_director_id'] = "s.area_director_id"
        return res

    def _group_by_sale(self):
        res = super()._group_by_sale()
        res += """,
            s.team_leader_id,
            s.crm_area_id,
            s.area_director_id

        """
        return res
