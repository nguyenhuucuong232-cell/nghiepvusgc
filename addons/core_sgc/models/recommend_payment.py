# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError, UserError
from datetime import datetime


class RecommendPayment(models.Model):
    _name = 'recommend.payment'
    _inherit = ['portal.mixin', 'mail.thread', 'mail.activity.mixin']
    _description = 'Recommend payment'

    def _default_number(self):
        return self.env['ir.sequence'].next_by_code('recommend.payment')

    active = fields.Boolean(default=True)
    name = fields.Char('Recommend number', default=_default_number)
    title = fields.Char("Title")
    date_payment = fields.Datetime('Date payment', readonly=False)
    company_id = fields.Many2one('res.company', default=lambda self: self.env.company.id)
    partner_bank_ids = fields.Many2many(
        'res.partner.bank',
        string='Account payment',
        domain=lambda self: self._get_partner_bank_domain(),
        required=True
    )

    handover_minutes_id = fields.Many2one('handover.document.minutes', 'Handover minutes', domain="[('signed_contract_id','=', signed_contract_id),('state','=', 'completed')]")
    acceptance_minute_id = fields.Many2one('acceptance.minute', 'Acceptance minute', domain="[('signed_contract_id','=', signed_contract_id),('state','=', 'completed')]")
    domain_invoice_ids = fields.Many2many('account.move', related='signed_contract_id.order_id.invoice_ids')
    account_move_id = fields.Many2one('account.move', 'Account move', domain="[('id','in', domain_invoice_ids),('payment_state','=', 'not_paid')]")
    amount = fields.Monetary('Amount payment', compute='compute_amount_payment', store=True, readonly=False)
    currency_id = fields.Many2one('res.currency', related='signed_contract_id.order_id.currency_id')
    vat = fields.Integer('VAT')
    partner_id = fields.Many2one('res.partner', 'Partner', domain="['|',('is_company','=', True),('parent_id','=', False)]")
    per_payment = fields.Float('Percent payment (%)', readonly=True, compute="_compute_per_payment")
    duration_payment = fields.Integer('Duration payment')
    duration_payment_type = fields.Selection([
        ('day', 'day'),
        ('month', 'month'),
        ('year', 'year'),
    ], default='day')

    payment_type = fields.Selection([
        ('percent', 'Percent'),
        ('fix_amount', 'Fix Amount'),
    ], string="Payment type", default='percent')

    # payment_method = fields.Selection([
    #     ('cash', 'Cash'),
    #     ('transfer', 'Transfer'),
    #     ('cast_transfer', 'Cash or transfer')
    # ], string="Payment method")
    payment_method_id = fields.Many2one('co.payment.method', string="Payment method", required=True)

    payment_term_id = fields.Many2one('account.payment.term', 'Payment term')

    invoices_monitoring_result = fields.Char('Invoices and monitoring results')
    payment_records = fields.Html('Payment records')
    state = fields.Selection([
        ('new', 'Newly created'),
        ('paid', 'Paid'),
        ('cancel', 'Canceled'),
    ], string="State", default='new')

    contract_signing_date = fields.Datetime('Contract Signing Date', readonly=False, compute='compute_contract_signing_date', store=True)
    date_handover = fields.Datetime('Date handover', readonly=False)
    date_acceptance = fields.Datetime('Date of acceptance', compute='compute_date_acceptance', store=True)
    invoice_date = fields.Datetime('Invoice Date', readonly=False)
    customer_code = fields.Char('Customer Code', related="partner_id.customer_code")

    signed_contract_id = fields.Many2one('signed.contract', string="Number Contract")
    domain_signed_contract_id = fields.Char(compute='_compute_domain_signed_contract_id')

    # Trần Minh Mẫn custom
    order_id = fields.Many2one('sale.order', string="Order", domain=[('state', '=', 'sale')])
    account_payment_count = fields.Integer('Account payment count', compute='_compute_account_payment_count')
    active_model = fields.Char()

    advance_payment = fields.Boolean('Advance payment')

    @api.model
    def _get_partner_bank_domain(self):
        company_partner = self.env.company.partner_id
        if company_partner:
            return [('id', 'in', company_partner.bank_ids.ids)]
        return []

    @api.depends('order_id')
    @api.onchange('order_id')
    def _compute_domain_signed_contract_id(self):
        """
        Compute the domain for the signed contract based on the order_id.

        This method is triggered when the order_id field changes. It sets the
        domain_signed_contract_id field to filter signed contracts based on the
        current order_id or the contract state if no order is selected.

        Decorators:
            @api.depends('order_id'): Specifies that this method depends on the order_id field.
            @api.onchange('order_id'): Triggers this method when the order_id field changes.
        """
        for rec in self:
            if rec.order_id:
                rec.domain_signed_contract_id = [('order_id.id', '=', rec.order_id.id)]
            else:
                rec.domain_signed_contract_id = [('state', 'not in', ['new', 'canceled'])]

    @api.onchange('signed_contract_id')
    @api.depends('per_payment', 'signed_contract_id')
    def compute_amount_payment(self):
        for res in self:
            amount = 0
            if res.signed_contract_id and res.signed_contract_id.order_id:
                amount = res.signed_contract_id.order_id.amount_total
            if res.order_id:
                amount = res.order_id.amount_total
            res.amount = round((amount * res.per_payment) / 100, 0)

    @api.depends('amount')
    def _compute_per_payment(self):
        for res in self:
            if res.order_id and res.order_id.amount_total > 0:
                # Tính phần trăm mà không nhân với 100 vì đã có widget xử lý
                per_payment = round((res.amount / res.order_id.amount_total) * 100, 2)  # Giữ 4 chữ số thập phân để đảm bảo độ chính xác
                # if per_payment > 100:  # 1 = 100% (do widget)
                #     raise UserError('Payment percentage must be less than or equal to 100%')
                res.per_payment = per_payment
            else:
                res.per_payment = 0

    @api.constrains('amount', 'per_payment')
    def _check_amount_per_payment(self):
        for res in self:
            if res.amount <= 0:
                raise UserError('Amount must be greater than 0')
            if res.per_payment <= 0 or res.per_payment > 100:
                raise UserError('Payment percentage must be between 1% and 100%')

    @api.onchange('handover_minutes_id')
    def onechange_date_handover(self):
        self.ensure_one()
        if self.handover_minutes_id:
            self.date_handover = self.handover_minutes_id.date_handover

    @api.depends('handover_minutes_id')
    def compute_date_handover(self):
        self.ensure_one()
        if self.handover_minutes_id:
            self.date_handover = self.handover_minutes_id.date_handover

    @api.onchange('acceptance_minute_id')
    def onchange_acceptance_minute_id(self):
        self.ensure_one()
        if self.acceptance_minute_id:
            self.date_acceptance = self.acceptance_minute_id.date_create

    @api.depends('acceptance_minute_id')
    def compute_date_acceptance(self):
        for rec in self:
            if rec.acceptance_minute_id:
                rec.date_acceptance = rec.acceptance_minute_id.date_create

    @api.depends('signed_contract_id')
    def compute_contract_signing_date(self):
        for rec in self:
            if rec.signed_contract_id:
                rec.contract_signing_date = rec.signed_contract_id.start_date

    def cron_update_date_recommend_payment(self):
        search_signed_contract = self.env['recommend.payment'].search([('signed_contract_id', '!=', False)])
        search_handover_minutes = self.env['recommend.payment'].search([('handover_minutes_id', '!=', False)])
        search_acceptance_minute_recommend = self.env['recommend.payment'].search([('acceptance_minute_id', '!=', False)])
        search_account_move = self.env['recommend.payment'].search([('account_move_id', '!=', False)])
        search_acceptance_minute_acceptance = self.env['acceptance.minute'].search([('signed_contract_id', '!=', False)])
        search_handover_minutes_acceptance = self.env['acceptance.minute'].search([('handover_minutes_id', '!=', False)])
        for rec in search_signed_contract:
            rec.write({
                'contract_signing_date': rec.signed_contract_id.start_date
            })
        for rec in search_handover_minutes:
            rec.write({
                'date_handover': rec.handover_minutes_id.date_handover
            })
        for rec in search_acceptance_minute_recommend:
            rec.write({
                'date_acceptance': rec.acceptance_minute_id.date_create,
            })
        for rec in search_account_move:
            rec.write({
                'invoice_date': rec.account_move_id.invoice_date,
            })
        for record in search_acceptance_minute_acceptance:
            record.write({
                'contract_signing_date': record.signed_contract_id.start_date,
                'date_handover_minute': record.handover_minutes_id.date_handover,
            })
        for record in search_handover_minutes_acceptance:
            record.write({
                'date_handover_minute': record.handover_minutes_id.date_handover,
            })

    # def cron_update_date_recommend_payment(self):
    # 	search_recommend_payment = self.env['recommend.payment'].search([
    # 		('signed_contract_id', '!=', False),
    # 		# ('handover_minutes_id', '!=', False),
    # 		# ('acceptance_minute_id', '!=', False),
    # 		# ('account_move_id', '!=', False)
    # 		])
    # 	search_acceptance_minute = self.env['acceptance.minute'].search([
    # 		('signed_contract_id','!=',False),
    # 		# ('handover_minutes_id','!=',False)
    # 	])
    # 	for record in search_recommend_payment:
    # 		record.write({
    # 			'contract_signing_date': record.signed_contract_id.start_date,
    # 			# 'date_handover': record.handover_minutes_id.date_handover,
    # 			# 'date_acceptance': record.acceptance_minute_id.date_create,
    # 			# 'invoice_date': record.account_move_id.invoice_date,
    # 		})

    @api.onchange('account_move_id')
    def onchang_account_move_id(self):
        self.ensure_one()
        if self.account_move_id:
            self.invoice_date = self.account_move_id.invoice_date

    @api.onchange('signed_contract_id', 'order_id', 'account_move_id')
    def change_signed_contract_id(self):
        self.ensure_one()
        if self.signed_contract_id:
            self.contract_signing_date = self.signed_contract_id.start_date
            sale_id = self.signed_contract_id.order_id
            vat = False
            if sale_id and sale_id.order_line.mapped('tax_id'):
                vat = max(sale_id.order_line.mapped('tax_id').mapped('amount'))

            self.write({
                'order_id': self.signed_contract_id.order_id.id,
                'partner_id': self.signed_contract_id.partner_id.id,
                'payment_term_id': sale_id.payment_term_id.id,
                'vat': vat,
            })
        if self.order_id:
            self.write({
                'partner_id': self.order_id.partner_id.id,
            })
        if self.account_move_id:
            self.invoice_date = self.account_move_id.invoice_date
            self.write({
                'partner_id': self.account_move_id.partner_id.id,
            })

    def action_confirm_payment(self, date_payment):
        if self.signed_contract_id:
            total_amount_payment = self.env['recommend.payment'].search([
                ('signed_contract_id', '=', self.signed_contract_id.id),
                ('state', '=', 'paid')
            ]).mapped('amount')
            # if self.signed_contract_id:
            #     if sum(total_amount_payment) >= self.signed_contract_id.amount_total:
            #         self.signed_contract_id.write({
            #             'state': 'completion'
            #         })

        self.write({'state': 'paid', 'date_payment': date_payment})

    def unlink(self):
        for rec in self:
            payment = self.env['account.payment'].search([('recommend_payment_id', '=', rec.id)])
            if payment.filtered(lambda x: x.state == 'posted'):
                raise UserError(_('You can not cancel this payment because it has been posted.'))
        return super(RecommendPayment, self).unlink()

    def action_cancel(self):
        payment = self.env['account.payment'].search([('recommend_payment_id', '=', self.id)])
        if payment.filtered(lambda x: x.state == 'posted'):
            raise UserError(_('You can not cancel this payment because it has been posted.'))

        # if self.signed_contract_id:
        #     self.signed_contract_id.state = 'processing'
        self.write({'state': 'cancel'})

    def action_register_payment(self):
        ''' Open the account.payment.register wizard to pay the selected journal items.
        :return: An action opening the account.payment.register wizard.
        '''
        active_model = 'recommend.payment'
        active_ids = self.order_id.ids
        if self.active_model == 'account.move':
            active_model = 'account.move'
            active_ids = self.account_move_id.ids
        if self.active_model == 'sale.order':
            active_model = 'sale.order'
            active_ids = self.order_id.ids
        return {
            'name': _('Register Payment'),
            'res_model': 'account.payment.register',
            'view_mode': 'form',
            'views': [[False, 'form']],
            'context': {
                'active_model': active_model,
                'active_ids': active_ids,
                'recommend_payment_id': self.id,
            },
            'target': 'new',
            'type': 'ir.actions.act_window',
        }

    def _compute_account_payment_count(self):
        """
        Compute the count of account payments associated with each record.

        This method iterates through the records and sets the 'account_payment_count'
        field for each record by counting the number of account payments that have
        their 'recommend_payment_id' field set to the current record's ID.
        """
        for rec in self:
            count = self.env['account.payment'].search_count([('recommend_payment_id', '=', rec.id)])
            rec.account_payment_count = count

            if count == 0:
                rec.state = 'new'

    def action_view_account_payments(self):
        """
        Open the account payments associated with the current record.

        This method returns an action that opens the account payments associated with
        the current record in a tree view.

        Returns:
            dict: An action that opens the account payments associated with the current record in a tree view.
        """
        self.ensure_one()
        return {
            'name': _('Account Payments'),
            'type': 'ir.actions.act_window',
            'res_model': 'account.payment',
            'view_mode': 'tree,form',
            'domain': [('recommend_payment_id', '=', self.id)],
            'context': {'default_recommend_payment_id': self.id},
        }
