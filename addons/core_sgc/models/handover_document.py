# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError
from datetime import datetime

class HandoverDocument(models.Model):
	_name = 'handover.document'
	_description = 'Handover document'

	active = fields.Boolean(default=True)
	name = fields.Char('Handover document', required=True)
	formality_id = fields.Many2one('handover.formality', 'Handover formality')
	quantity = fields.Integer('Handover quantity')

class HandoverDocumentMinutes(models.Model):
	_name = 'handover.document.minutes'
	_inherit = ['portal.mixin', 'mail.thread', 'mail.activity.mixin']
	_description = 'Document handover minutes'

	active = fields.Boolean(default=True)
	name = fields.Char('Number minutes')
	title= fields.Char('Title')
	date_create = fields.Datetime('Date create', default=lambda self: fields.Datetime.now())
	date_handover = fields.Datetime('Date handover', readonly=True)
	project = fields.Char('Project')
	handover_agency_id = fields.Many2one('res.company','Document handover agency')
	receiving_agency_id = fields.Many2one('res.partner','Document receiving agency',
										  # domain="['|',('is_company','=',True),('parent_id','=',False)]"
										  )
	date_signed = fields.Datetime('Date signed', compute='compute_contract_signing_date', store=True)
	partner_ids = fields.Many2many('res.partner', string='Partners',compute="_compute_partner_domain")
	receiving_represent_id = fields.Many2one('res.partner','Receiving represent',store=True,
											 # domain="['|',('id','=', receiving_agency_id),('parent_id','=', receiving_agency_id)]"
											 )
	handover_represend_id = fields.Many2one('hr.employee','Handover represent')
	is_print_signer = fields.Boolean('Print signer')
	state = fields.Selection([
			('new','Newly created'),
			('completed','Handover completed'),
			('cancel','Canceled'),
		], string="State", default='new')
	customer_code_receiving_represent_id = fields.Char('Receiving represent code', related="receiving_represent_id.customer_code")
	customer_code_receiving_agency_id = fields.Char('Receiving agency code', related="receiving_agency_id.customer_code")


	details_ids = fields.One2many('handover.document.minutes.details','handover_minutes_id','Handover details')
	signed_contract_id = fields.Many2one("signed.contract", domain="[('state','not in',['new','canceled'])]")
	content = fields.Html('Content minutes')

	@api.onchange('receiving_agency_id')
	def onchange_receiving_agency_id(self):
		for rec in self:
			if rec.receiving_agency_id:
				rec.receiving_represent_id = rec.receiving_agency_id
			else:
				rec.receiving_represent_id = False


	@api.depends('receiving_agency_id')
	def _compute_partner_domain(self):
		for res in self:
			array = []
			res.partner_ids = False
			if res.receiving_agency_id:
				array.append(res.receiving_agency_id.id)
				search_partner = self.env['res.partner'].search([('parent_id','=', res.receiving_agency_id.id)])
				for se in search_partner:
					array.append(se.id)
			if array:
				res.partner_ids = [(6, 0, array)]



	def write(self, vals):
		res = super(HandoverDocumentMinutes, self).write(vals)
		if 'date_handover' in vals:
			for rex in self:
				search_recommend_payment = self.env['recommend.payment'].search([('handover_minutes_id','=',rex.id)])
				for rec in search_recommend_payment:
					rec.write({
						'date_handover': self.date_handover
					})
				search_recommend_payment = self.env['acceptance.minute'].search([('handover_minutes_id', '=', rex.id)])
				for rec in search_recommend_payment:
					rec.write({
						'date_handover_minute': self.date_handover
					})
		return res
	def compute_contract_signing_date(self):
		for rec in self:
			if rec.signed_contract_id:
				rec.date_signed = rec.signed_contract_id.start_date

	@api.onchange('handover_agency_id')
	def change_handover_agency(self):
		for res in self:
			if res.handover_agency_id:
				res.handover_represend_id = res.handover_agency_id.represent_id.id

	@api.onchange('signed_contract_id')
	def onchange_signed_contract_id(self):
		for res in self:
			if res.signed_contract_id:
				res.update({
					'project': res.signed_contract_id.content_contract,
					'handover_agency_id': res.signed_contract_id.company_id.id,
					'receiving_agency_id': res.signed_contract_id.partner_id.id,
					'date_signed': res.signed_contract_id.start_date,
					'handover_represend_id': res.signed_contract_id.represent_employee_id.id,
				})				

	def action_handover(self):
		if self.signed_contract_id:
			self.signed_contract_id.write({
				'state':'handover'
			})

		self.write({
			'date_handover': datetime.now(),
			'state': 'completed'
		})

	def action_cancel(self):
		self.write({
			'state': 'cancel'
		})

class HandoverDocumentMinutesLine(models.Model):
	_name = 'handover.document.minutes.details'
	_description = 'Handover details'

	handover_minutes_id = fields.Many2one('handover.document.minutes')
	handover_document_id = fields.Many2one('handover.document', 'Document content')
	has_name_company = fields.Boolean('Company name included')
	quantity = fields.Integer('Handover quantity')
	formality_id = fields.Many2one('handover.formality', 'Formality')
	supply_date = fields.Datetime('Supply date')
	note = fields.Text('Note')

	@api.onchange('handover_document_id')
	def onchange_handover_document_id(self):
		for res in self:
			if res.handover_document_id:
				res.update({
					'formality_id': res.handover_document_id.formality_id.id,
					'quantity': res.handover_document_id.quantity
				})