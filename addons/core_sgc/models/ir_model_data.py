# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo import api, fields, models, _
from odoo.tools.misc import formatLang
from odoo.tools import DEFAULT_SERVER_DATETIME_FORMAT, float_compare

class IrModelData(models.Model):
    _inherit = "ir.model.data"
    
    def init(self):
        rules = ('res_partner_rule_private_employee', 'res_partner_rule_private_group', 'crm_rule_personal_lead_1',
            'sale_order_see_all', 'sale_order_personal_rule', 'crm_rule_personal_lead',
            'sale_order_sales_team_leader_rule','sale_order_line_team_leader_rule','sale_order_rule_area_director',
            'sale_order_line_rule_area_director','sale_order_report_rule_area_director','sale_order_report_rule_saleman_leader',
            'res_partner_rule_view_customer_business','res_partner_rule_view_customer_business_team_lead',
            'crm_rule_area_director','cron_handling_non_interactive_lead'
        )
        noupdate_ids = self.search([('name', 'in', rules),('noupdate','=',True)])
        for data in noupdate_ids:
            data.noupdate = False