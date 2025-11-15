# -*- coding: utf-8 -*-
from odoo import api, fields, models, _, Command


class ResConfigSettings(models.TransientModel):
    _inherit = 'res.config.settings'

    handling_non_interactive_lead = fields.Boolean("Handling Non-Interactive Opportunity", related="company_id.handling_non_interactive_lead", readonly=False)
    process_time = fields.Integer("Process time", related="company_id.process_time", readonly=False)
    reminder_time = fields.Integer('Reminder time', related="company_id.reminder_time", readonly=False)
    process_only_state_ids = fields.Many2many('crm.stage', string="Process only in stages", related="company_id.process_only_state_ids", readonly=False)
    number_frequency_order = fields.Float("Number frequency order", config_parameter='sgc_app.number_frequency_order', readonly=False)
