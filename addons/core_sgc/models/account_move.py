# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo import api, fields, models, _
from collections import defaultdict
from contextlib import contextmanager
from datetime import date
import logging
import re

from odoo import api, fields, models, Command, _
from odoo.exceptions import ValidationError, UserError
from odoo.osv import expression
from odoo.tools import frozendict, format_date, float_compare, Query
from odoo.tools.sql import create_index, SQL
from odoo.addons.web.controllers.utils import clean_action

from odoo.addons.account.models.account_move import MAX_HASH_VERSION


_logger = logging.getLogger(__name__)

import json
from decimal import Decimal, ROUND_HALF_UP, ROUND_DOWN


class AccountMove(models.Model):
    _inherit = 'account.move'

    customer_discount = fields.Float('Customer discount', related="sale_order_id.customer_discount", store=True)
    amount_before_discount = fields.Float('Amount before discount', related="sale_order_id.amount_before_discount", store=True)
    # amount_tax_after_discount = fields.Float('Amount tax', compute="_compute_price_after_discount", store=True)
    team_leader_id = fields.Many2one('res.users', 'Team Leader', related='team_id.user_id', readonly=True, store=True)
    crm_area_id = fields.Many2one('crm.area', 'Area')
    compute_crm_area = fields.Char(compute='_compute_crm_area')
    area_director_id = fields.Many2one('res.users', 'Department Manager', related='crm_area_id.director_id', readonly=True, store=True)
    partner_shipping_ids = fields.Many2many('res.partner', string='Partners', compute="_compute_partner_shipping_domain")
    team_ids_domain = fields.Many2many(
        'crm.team', compute='_compute_team_ids_domain')
    # overide
    team_id = fields.Many2one('crm.team', domain='[("id", "in", team_ids_domain),"|", ("company_id", "=", False), ("company_id", "=", company_id)]')
    customer_code = fields.Char(related='partner_id.customer_code', string='Customer Code')

    # Trần Minh Mẫn custom
    sale_order_id = fields.Many2one('sale.order', string='Sale Order', readonly=True, copy=False)
    count_recommend_payment = fields.Integer(string="Recommend Payment Count", compute="_compute_recommend_payment_count")

    analytic_distribution = fields.Json(string="Analytic Distribution", inverse="_inverse_analytic_distribution")
    analytic_precision = fields.Integer(string="Analytic Precision", default=lambda self: self.env['decimal.precision'].precision_get("Percentage Analytic"))

    def _inverse_analytic_distribution(self):
        """ Unlink and recreate analytic_lines when modifying the distribution."""
        lines_to_modify = self.env['account.move.line'].browse([
            line.id for move in self for line in move.line_ids
        ])
        lines_to_modify.analytic_line_ids.unlink()
        lines_to_modify._create_analytic_lines()

    @api.depends('partner_id')
    def _compute_partner_shipping_domain(self):
        for res in self:
            array = []
            res.partner_shipping_ids = False
            if res.partner_id:
                array.append(res.partner_id.id)
                search_partner = self.env['res.partner'].search([('parent_id', '=', res.partner_id.id)])
                for se in search_partner:
                    array.append(se.id)
            if array:
                res.partner_shipping_ids = [(6, 0, array)]

    @api.onchange('analytic_distribution')
    def _onchange_analytic_distribution(self):
        """
        Cập nhật analytic_distribution cho các dòng hóa đơn khi thay đổi analytic_distribution.
        Đảm bảo dữ liệu luôn được lưu dưới dạng dictionary hợp lệ.
        """
        analytic_distribution_dict = self.analytic_distribution or {}

        for line in self.invoice_line_ids.filtered(lambda l: l.exists()):
            line.analytic_distribution = analytic_distribution_dict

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
                domain = [('leader_ids', 'in', res.team_leader_id.ids)]

            res.compute_crm_area = json.dumps(domain)

    def get_signed_contract(self, order_id):
        if order_id:
            search_contract = self.env['signed.contract'].search([('order_id', '=', order_id)])
            return search_contract
        return False

    def action_recommend_payment(self):
        result = {
            "type": "ir.actions.act_window",
            "res_model": "recommend.payment",
            "name": _("Recommend payment"),
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_active_model': 'account.move',
                'default_signed_contract_id': self.get_signed_contract(self.sale_order_id.id).id if self.get_signed_contract(self.sale_order_id.id) else '',
                'default_order_id': self.sale_order_id.id if self.sale_order_id else '',
                'default_account_move_id': self.id,
            }
        }
        return result

    def _compute_recommend_payment_count(self):
        for res in self:
            search_recommend_payment = self.env['recommend.payment'].search([('account_move_id', '=', res.id)])
            res.count_recommend_payment = len(search_recommend_payment)

    def action_view_recommend_payment_ids(self):
        result = {
            "type": "ir.actions.act_window",
            "res_model": "recommend.payment",
            "name": _("Recommend payment"),
            'view_mode': 'tree,form',
            'domain': [('account_move_id', '=', self.id)],
            'context': {
                'default_account_move_id': self.id,
            }
        }
        return result

    @api.depends('invoice_line_ids', 'invoice_line_ids.price_unit')
    def _compute_customer_discount(self):
        for mov in self:
            line_ids = mov.invoice_line_ids.filtered(lambda x: not x.display_type and x.price_unit < 0)
            mov.customer_discount = sum(line_ids.mapped('price_unit'))

    @api.depends('invoice_line_ids', 'invoice_line_ids.price_subtotal', 'invoice_line_ids.price_unit')
    def _compute_amount_before_discount(self):
        for mov in self:
            line_ids = mov.invoice_line_ids.filtered(lambda x: not x.display_type and x.price_unit > 0)
            mov.amount_before_discount = sum(line_ids.mapped('price_subtotal'))

    def _update_tax_lines(self):
        """
        Update tax lines for the current account move based on customer discounts.

        This method recalculates the tax lines by applying the customer discount
        to the untaxed amount. It adjusts the debit, credit, and balance fields
        of tax lines and ensures the total credit matches the total amount after
        discount application. It also handles currency adjustments for tax lines
        with a specified currency.

        The method assumes the current record is a single account move and modifies
        it in place. It skips processing if the customer discount is not applicable
        or if the untaxed amount is zero.

        Raises:
            ZeroDivisionError: If division by zero occurs during discount ratio calculation.
        """
        self.ensure_one()

        # Skip processing if customer discount is not applicable or untaxed amount is zero
        if not hasattr(self, 'customer_discount') or not self.customer_discount or self.amount_untaxed == 0:
            return

        # Temporarily disable move validity checks
        self = self.with_context(check_move_validity=False)

        # Filter tax lines from the account move lines
        tax_lines = self.line_ids.filtered(lambda l: l.tax_line_id)

        # Calculate discount ratio based on customer discount and untaxed amount
        discount_ratio = self.customer_discount / self.amount_untaxed if self.amount_untaxed else 0

        for tax_line in tax_lines:
            tax = tax_line.tax_line_id

            # Filter product lines that have the same tax applied
            product_lines = self.invoice_line_ids.filtered(lambda l: tax._origin.id in l.tax_ids.ids)
            total_base = sum(product_lines.mapped('price_subtotal'))

            try:
                # Calculate the discounted base and new tax value
                discounted_base = total_base * (1 - discount_ratio)
                new_tax_value = self.currency_id.round((discounted_base * tax.amount) / 100)

                abs_tax_value = abs(new_tax_value)

                # Adjust debit, credit, and balance fields based on move type
                if self.move_type in ('out_invoice', 'in_refund'):
                    tax_line.debit = 0.0
                    tax_line.credit = abs_tax_value
                    tax_line.balance = -abs_tax_value
                else:
                    tax_line.debit = abs_tax_value
                    tax_line.credit = 0.0
                    tax_line.balance = abs_tax_value

                # Adjust amount_currency field if currency is specified
                if tax_line.currency_id:
                    sign = -1 if self.move_type in ('out_invoice', 'in_refund') else 1
                    tax_line.amount_currency = abs_tax_value * sign

            except ZeroDivisionError:
                continue

        # Filter line ids excluding display types not related to product or rounding
        line_ids = self.line_ids.filtered(lambda l: (not l.display_type or l.display_type in ('product', 'rounding')))
        if not line_ids:
            return

        total_discount = Decimal(str(self.customer_discount))
        total_amount = sum(Decimal(str(l.credit)) for l in line_ids)

        if total_amount > 0:
            applied_discount = Decimal("0.00")
            last_line = line_ids[-1]

            for line in line_ids:
                line_ratio = Decimal(str(line.credit)) / total_amount
                discount_for_line = (total_discount * line_ratio).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

                actual_discount = min(discount_for_line, Decimal(str(line.credit)))

                new_credit = Decimal(str(line.credit)) - actual_discount
                new_balance = Decimal(str(line.balance)) + actual_discount

                line.write({
                    'debit': 0.0,
                    'credit': float(new_credit),
                    'balance': float(new_balance)
                })

                applied_discount += actual_discount

            # Check and correct any remaining balance discrepancy
            total_credit = sum(l.credit for l in self.line_ids)
            balance_diff = self.amount_total - total_credit

            if abs(balance_diff) > Decimal("0.00"):
                last_line.write({
                    'credit': last_line.credit + balance_diff,
                    'balance': last_line.balance - balance_diff
                })
        else:
            # Adjust balance for lines with account type 'asset_receivable' or 'liability_payable'
            balance_lines = self.line_ids.filtered(
                lambda l: l.account_id.account_type in ('asset_receivable', 'liability_payable')
            )
            if balance_lines:
                balance_line = balance_lines[0]
                new_balance = Decimal(str(balance_line.balance)) + total_discount
                balance_line.write({
                    'balance': float(new_balance)
                })
                if balance_line.currency_id:
                    sign = 1 if new_balance > 0 else -1
                    balance_line.amount_currency = abs(float(new_balance)) * sign

    # @api.depends(
    #     'line_ids.matched_debit_ids.debit_move_id.move_id.payment_id.is_matched',
    #     'line_ids.matched_debit_ids.debit_move_id.move_id.line_ids.amount_residual',
    #     'line_ids.matched_debit_ids.debit_move_id.move_id.line_ids.amount_residual_currency',
    #     'line_ids.matched_credit_ids.credit_move_id.move_id.payment_id.is_matched',
    #     'line_ids.matched_credit_ids.credit_move_id.move_id.line_ids.amount_residual',
    #     'line_ids.matched_credit_ids.credit_move_id.move_id.line_ids.amount_residual_currency',
    #     'line_ids.balance',
    #     'line_ids.currency_id',
    #     'line_ids.amount_currency',
    #     'line_ids.amount_residual',
    #     'line_ids.amount_residual_currency',
    #     'line_ids.payment_id.state',
    #     'line_ids.full_reconcile_id',
    #     'customer_discount',  # Thêm trường customer_discount
    #     'state')
    # def _compute_amount(self):
    #     # Gọi phương thức gốc
    #     super()._compute_amount()
    #
    #     # Ghi đè giá trị thuế cho các hóa đơn có giảm giá
    #     for move in self:
    #         if move.is_invoice(True) and hasattr(move, 'customer_discount') and move.customer_discount:
    #             # Tính giá trị thuế mới
    #             new_tax_amount = move._compute_tax_with_discount()
    #
    #             # Làm tròn giá trị thuế
    #             new_tax_amount = move.currency_id.round(new_tax_amount)
    #
    #             # Tính toán giá trị sau giảm giá
    #             if hasattr(move, 'is_percentage') and move.is_percentage:
    #                 price_after_discount = move.amount_untaxed * (1 - move.customer_discount / 100)
    #             else:
    #                 price_after_discount = move.amount_untaxed - move.customer_discount
    #
    #             # Cập nhật giá trị thuế và tổng
    #             move.amount_tax = new_tax_amount
    #             move.price_after_discount = price_after_discount
    #             move.amount_total = price_after_discount + new_tax_amount
    #             move.amount_residual = move.amount_total
    #
    #             sign = move.direction_sign
    #             move.amount_tax_signed = -new_tax_amount if move.move_type in ('out_invoice', 'in_refund') else new_tax_amount
    #             move.amount_total_signed = abs(move.amount_total) if move.move_type == 'entry' else -(sign * move.amount_total)
    #             move.amount_total_in_currency_signed = abs(move.amount_total) if move.move_type == 'entry' else -(sign * move.amount_total)
    #
    #             # Cập nhật các dòng thuế trong line_ids
    #             move._update_tax_lines()

    # def _compute_tax_with_discount(self):
    #     self.ensure_one()
    #     if not hasattr(self, 'customer_discount') or not self.customer_discount or self.amount_untaxed == 0:
    #         return self.amount_tax  # Trả về giá trị thuế gốc nếu không có giảm giá
    #
    #     tax_amount = 0.0
    #     # Lấy các dòng sản phẩm
    #     # product_id = self.env.ref('biz_client_hsevn.product_product_customer_discount')
    #     product_lines = self.invoice_line_ids.filtered(lambda l: not l.display_type or l.display_type in ('product', 'rounding'))
    #     self.amount_untaxed = sum(product_lines.mapped('price_subtotal'))
    #
    #     # Đảm bảo customer_discount là phần trăm hoặc số tiền tùy theo cách bạn định nghĩa
    #     if hasattr(self, 'is_percentage') and self.is_percentage:
    #         # Nếu customer_discount là phần trăm
    #         self.price_after_discount = self.amount_untaxed * (1 - self.customer_discount / 100)
    #     else:
    #         # Nếu customer_discount là số tiền cố định
    #         self.price_after_discount = self.amount_untaxed - self.customer_discount
    #
    #     # Lấy tất cả các loại thuế từ các dòng hóa đơn
    #     invoice_line_taxes = self.mapped('invoice_line_ids.tax_ids')
    #
    #     # Tính lại thuế cho từng loại thuế
    #     for tax in invoice_line_taxes:
    #         # Tìm các dòng sản phẩm áp dụng thuế này
    #         lines_with_tax = product_lines.filtered(lambda x: tax._origin.id in x.tax_ids.ids)
    #         total_base = sum(lines_with_tax.mapped('price_subtotal'))
    #
    #         try:
    #             # Áp dụng công thức thuế với discount
    #             discount_ratio = self.customer_discount / self.amount_untaxed if self.amount_untaxed else 0
    #             discounted_base = total_base * (1 - discount_ratio)
    #             tax_value = (discounted_base * tax.amount) / 100
    #             tax_amount += tax_value
    #         except ZeroDivisionError:
    #             tax_amount += 0
    #
    #     return tax_amount


class MoveLine(models.Model):
    _inherit = 'account.move.line'

    frequency = fields.Float('Frequency', store=True)
    analytic_distribution = fields.Json(inverse="_inverse_analytic_distribution")

    def _convert_to_tax_base_line_dict(self, **kwargs):
        result = super(MoveLine, self)._convert_to_tax_base_line_dict(**kwargs)
        if self.frequency and self.sale_line_ids and self.sale_line_ids.order_id and self.sale_line_ids.order_id.have_frequency:
            result.update({
                'frequency': self.frequency
            })
        return result

    @api.depends('quantity', 'discount', 'price_unit', 'tax_ids', 'currency_id', 'move_id.customer_discount', 'frequency')
    def _compute_totals(self):
        for line in self:
            if line.display_type != 'product':
                line.price_total = line.price_subtotal = False
                continue  # Bỏ qua dòng không phải sản phẩm

            # Tính giá sau giảm giá
            line_discount_price_unit = line.price_unit * (1 - (line.discount / 100.0))
            subtotal = line.quantity * line_discount_price_unit

            # order_line
            if line.sale_line_ids:
                order_line = line.sale_line_ids[0]
                frequency = order_line.frequency if order_line.frequency and order_line.order_id.have_frequency else 0
            else:
                frequency = 0
            # Tính toán thuế nếu có
            if line.tax_ids:
                taxes_res = line.tax_ids.compute_all(
                    line_discount_price_unit,
                    quantity=line.quantity,
                    currency=line.currency_id,
                    product=line.product_id,
                    partner=line.partner_id,
                    is_refund=line.is_refund,
                    frequency=frequency,
                )
                line.price_subtotal = taxes_res['total_excluded']
                line.price_total = taxes_res['total_included']
            else:
                line.price_total = line.price_subtotal = subtotal

    @api.depends('tax_ids', 'currency_id', 'partner_id', 'analytic_distribution', 'balance', 'partner_id', 'move_id.partner_id', 'price_unit', 'quantity', 'frequency')
    def _compute_all_tax(self):
        for line in self:
            sign = line.move_id.direction_sign
            if line.display_type == 'tax':
                line.compute_all_tax = {}
                line.compute_all_tax_dirty = False
                continue
            if line.display_type == 'product' and line.move_id.is_invoice(True):
                amount_currency = sign * line.price_unit * (1 - line.discount / 100)
                handle_price_include = True
                quantity = line.quantity
            else:
                amount_currency = line.amount_currency
                handle_price_include = False
                quantity = 1
            compute_all_currency = line.tax_ids.compute_all(
                amount_currency,
                currency=line.currency_id,
                quantity=quantity,
                product=line.product_id,
                partner=line.move_id.partner_id or line.partner_id,
                is_refund=line.is_refund,
                handle_price_include=handle_price_include,
                include_caba_tags=line.move_id.always_tax_exigible,
                fixed_multiplicator=sign,
                frequency=line.frequency,
            )
            rate = line.amount_currency / line.balance if line.balance else 1
            line.compute_all_tax_dirty = True
            line.compute_all_tax = {
                frozendict({
                    'tax_repartition_line_id': tax['tax_repartition_line_id'],
                    'group_tax_id': tax['group'] and tax['group'].id or False,
                    'account_id': tax['account_id'] or line.account_id.id,
                    'currency_id': line.currency_id.id,
                    'analytic_distribution': (tax['analytic'] or not tax['use_in_tax_closing']) and line.analytic_distribution,
                    'tax_ids': [(6, 0, tax['tax_ids'])],
                    'tax_tag_ids': [(6, 0, tax['tag_ids'])],
                    'partner_id': line.move_id.partner_id.id or line.partner_id.id,
                    'move_id': line.move_id.id,
                    'display_type': line.display_type,
                    'frequency': line.frequency,
                    'id': line.id,
                }): {
                    'name': tax['name'] + (' ' + _('(Discount)') if line.display_type == 'epd' else ''),
                    'balance': tax['amount'] / rate,
                    'amount_currency': tax['amount'],
                    'tax_base_amount': tax['base'] / rate * (-1 if line.tax_tag_invert else 1),
                }
                for tax in compute_all_currency['taxes']
                if tax['amount']
            }
            if not line.tax_repartition_line_id:
                line.compute_all_tax[frozendict({'id': line.id})] = {
                    'tax_tag_ids': [(6, 0, compute_all_currency['base_tags'])],
                }