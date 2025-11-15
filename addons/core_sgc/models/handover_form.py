# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError

class HandoverFormality(models.Model):
	_name = 'handover.formality'
	_description = 'Handover Formality'

	active = fields.Boolean(default=True)
	name = fields.Char('Formality')

	@api.model
	def create(self, vals):
		if vals.get('name', False):
			self.check_exits_name(vals['name'])
		return super().create(vals)

	def write(self, vals):
		if vals.get('name', False):
			self.check_exits_name(vals['name'], self.ids)
		return super().write(vals)

	def check_exits_name(self, name, ids =False):
		domain = [('name','=', name)]
		if ids:
			domain += [('id','not in', ids)]

		exists = self.search(domain)
		if exists:
			raise ValidationError(_('Formality must be unique!'))

