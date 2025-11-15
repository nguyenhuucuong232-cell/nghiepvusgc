# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError
import json
from datetime import date, datetime, time, timedelta
from dateutil.relativedelta import relativedelta
import traceback
import logging
_logger = logging.getLogger(__name__)
from odoo.exceptions import UserError

class CrmLead(models.Model):
	_inherit = 'crm.lead'

	team_id = fields.Many2one('crm.team', domain='[("id", "in", team_ids_domain),"|", ("company_id", "=", False), ("company_id", "=", company_id)]')
	team_leader_id = fields.Many2one('res.users','Team Leader', store=True)
	crm_area_id = fields.Many2one('crm.area', 'Department name')
	compute_crm_area = fields.Char(compute='_compute_crm_area')
	area_director_id = fields.Many2one('res.users', 'Department Manager', related='crm_area_id.director_id',readonly=True, store=True)

	salesperson_last_updated = fields.Datetime('Salesperson last interaction on', readonly=True)
	team_ids_domain = fields.Many2many(
		'crm.team', compute='_compute_team_ids_domain')
	customer_code = fields.Char('Customer Code', related="partner_id.customer_code")

	@api.depends('crm_area_id', 'crm_area_id.leader_ids')
	def _compute_team_ids_domain(self):
		for lead in self:
			team_ids = self.env['crm.team'].search([])
			if lead.crm_area_id and lead.crm_area_id.leader_ids:
				team_ids = self.env['crm.team'].search([('user_id', 'in', lead.crm_area_id.leader_ids.ids)])
			
			lead.team_ids_domain = team_ids.ids
	
	@api.depends('team_leader_id')
	def _compute_crm_area(self):
		for res in self:
			domain = []
			if res.team_leader_id:
				domain = [('leader_ids','in', res.team_leader_id.ids)]

			res.compute_crm_area = json.dumps(domain)

	@api.onchange('team_id')
	def _onchange_team_id(self):
		if self.team_id and self.team_id.user_id:
			area_ids = self.env['crm.area'].search([
				('leader_ids','in', self.team_id.user_id.ids)
			])
			if not self.crm_area_id and area_ids:
				self.crm_area_id = area_ids[0]
			elif area_ids and  self.crm_area_id and self.crm_area_id not in area_ids:
				self.crm_area_id = area_ids[0]


	def _prepare_opportunity_quotation_context(self):
		context = super(CrmLead, self)._prepare_opportunity_quotation_context()
		context.update({
			'default_crm_area_id': self.crm_area_id.id
		})

		return context

	@api.model
	def create(self, vals):
		if vals.get('user_id', False) == self.env.user.id:
			vals['salesperson_last_updated'] = datetime.now()

		return super(CrmLead, self).create(vals)

	def write(self, vals):
		user_id = vals.get('user_id', False) or self.user_id.id
		if user_id == self.env.user.id:
			vals['salesperson_last_updated'] = datetime.now()

		return super(CrmLead, self).write(vals)

	def _cron_handling_non_interactive_lead(self):
		company = self.env.company
		if not company.handling_non_interactive_lead:
			return True

		if company.reminder_time:
			date_check = datetime.now() - relativedelta(days=company.reminder_time)
			date_from = datetime.combine(date_check, time.min) - timedelta(hours=7)
			date_to = datetime.combine(date_check, time.max) - timedelta(hours=7)

			lead_search = self.env['crm.lead'].search([
					('type','=', 'opportunity'),('stage_id','in', company.process_only_state_ids.ids),
					('user_id','!=', False),
					('salesperson_last_updated','!=', False),
					('salesperson_last_updated','>=', date_from),
					('salesperson_last_updated','<=', date_to),
				])

			group_user = {}
			for lead in lead_search:
				if lead.user_id not in group_user:
					group_user[lead.user_id] = lead
				else:
					group_user[lead.user_id] += lead

			for user_id, lead_ids in group_user.items():
				reminder_mail = self.env.ref('biz_client_hsevn.email_template_reminder_lead')
				if reminder_mail:
					last_time = (lead_ids[0].salesperson_last_updated + relativedelta(days=company.process_time) + timedelta(hours=7)).strftime('%d/%m/%Y')

					context = {
						'lead_ids': lead_ids,
						'last_time': last_time,
					}
					reminder_mail.sudo().with_context(context).send_mail(user_id.id, force_send=True)

		if company.process_time:
			date_check = datetime.now() - relativedelta(days=company.process_time)
			compare_date = datetime.combine(date_check, time.max)

			lead_search = self.env['crm.lead'].search([
					('type','=', 'opportunity'),('stage_id','in', company.process_only_state_ids.ids),
					('user_id','!=', False),
					('salesperson_last_updated','!=', False),
					('salesperson_last_updated','<=', compare_date)
				])
			
			group_user = {}
			
			for lead in lead_search:
				if lead.team_leader_id and lead.team_leader_id not in group_user:
					group_user[lead.team_leader_id] = lead
				elif lead.team_leader_id and lead.team_leader_id in group_user:
					group_user[lead.team_leader_id] += lead

				lead.sudo().write({
					'user_id': False,
					'type': 'lead'
				})
					
			for team_leader_id, lead_ids in group_user.items():
				process_mail = self.env.ref('biz_client_hsevn.email_template_oved_opportunity_to_potential')
				if process_mail:
					context = {
						'lead_ids': lead_ids,
						'process_time': company.process_time,
					}
					process_mail.sudo().with_context(context).send_mail(team_leader_id.id, force_send=True)

	def cron_update_salesperson_last_updated(self):
		lead_ids = self.search([
			('salesperson_last_updated', '=', False)
		])
		for lead in lead_ids:
			lead.write({
				'salesperson_last_updated': datetime.now()
			})

