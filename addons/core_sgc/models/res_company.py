# -*- coding: utf-8 -*-
from odoo import api, fields, models, _, Command

class ResCompany(models.Model):
	_inherit = 'res.company'

	hotline = fields.Char('Hotline')
	street3 = fields.Char('Street 3')
	header_image = fields.Binary('Header report')
	represent_id = fields.Many2one('hr.employee',string='Represent')
	fax = fields.Char('Fax')

	handling_non_interactive_lead = fields.Boolean("Handling Non-Interactive Opportunity")
	process_time = fields.Integer("Process time")
	reminder_time = fields.Integer('Reminder time')
	process_only_state_ids = fields.Many2many('crm.stage',string="Process only in stages")
	ios = fields.Char('Mã ISO')