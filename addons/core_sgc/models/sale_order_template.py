# -*- coding: utf-8 -*-
from odoo import api, fields, models, _, Command

class SaleOrderTemplate(models.Model):
	_inherit = 'sale.order.template'

	
	have_frequency = fields.Boolean('Have Frequency?', default=False)
	number_quotation = fields.Char('Number of Quotation')
	contract_form_id = fields.Many2one('contract.form', string='Contract Form')

class SaleOrderTemplateLine(models.Model):
	_inherit = 'sale.order.template.line'

	stt = fields.Char('STT')

	tax_ids = fields.Many2many(
		comodel_name="account.tax",
		relation="account_tax_order_template_line_rel",
		column1="tax_id",
		column2="order_template_line_id",
		domain="[('type_tax_use', '=', 'sale')]"
	)
	sale_order_template_id = fields.Many2one(
        comodel_name='sale.order.template',
        string='Quotation Template Reference',
        index=True,required=False,
        ondelete='cascade')

	def _prepare_order_line_values(self):
		res = super(SaleOrderTemplateLine, self)._prepare_order_line_values()
		res.update({
			'stt': self.stt,
			'frequency': self.frequency,
			'tax_id': self.tax_ids.ids
		})
		return res