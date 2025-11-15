# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError
import json
from datetime import datetime

class MailActivity(models.Model):
	_inherit = 'mail.activity'


	@api.model
	def create(self, vals):
		res = super(MailActivity, self).create(vals)
		if res.res_id and res.res_model == 'crm.lead':
			lead_id = self.env['crm.lead'].browse(int(res.res_id))
			if lead_id and lead_id.user_id and lead_id.user_id.id == self.env.user.id:
				lead_id.write({
					'salesperson_last_updated': datetime.now()
				})
		return res