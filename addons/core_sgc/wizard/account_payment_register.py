# -*- coding: utf-8 -*-
from collections import defaultdict

from odoo import Command, models, fields, api, _
from odoo.exceptions import UserError
from odoo.tools import frozendict


class AccountPaymentRegister(models.TransientModel):
    _inherit = 'account.payment.register'

    sale_order_id = fields.Many2one('sale.order', string='Sale Order')
    account_id = fields.Many2one('account.account', string='Account')

    def get_recommend_payment(self, order_id):
        return self.env['recommend.payment'].search([('order_id', '=', order_id.id), ('state', '=', 'new')], limit=1)

    def _reconcile_payments(self, to_process, edit_mode=False):
        if self._context.get('active_model') == 'sale.order' or self._context.get('active_model') == 'recommend.payment':
            return
        super(AccountPaymentRegister, self)._reconcile_payments(to_process, edit_mode)

    @api.depends('can_edit_wizard')
    def _compute_group_payment(self):
        for wizard in self:
            if wizard.can_edit_wizard:
                batches = wizard._get_batches()
                if not isinstance(batches[0]['lines'], models.Model) or batches[0]['lines']._name != 'sale.order':
                    wizard.group_payment = len(batches[0]['lines'].move_id) == 1
                else:
                    wizard.group_payment = len(batches[0]['lines']) == 1
            else:
                wizard.group_payment = False

    def _get_total_amount_using_same_currency(self, batch_result, early_payment_discount=True):
        self.ensure_one()
        lines = batch_result['lines']
        amount = 0.0
        mode = False
        if not isinstance(lines[0], models.Model) or lines[0]._name != 'sale.order':
            moves = batch_result['lines'].mapped('move_id')
            for move in moves:
                if early_payment_discount and move._is_eligible_for_early_payment_discount(move.currency_id, self.payment_date):
                    amount += move.invoice_payment_term_id._get_amount_due_after_discount(move.amount_total, move.amount_tax)  # todo currencies
                    mode = 'early_payment'
                else:
                    for aml in batch_result['lines'].filtered(lambda l: l.move_id.id == move.id):
                        amount += aml.amount_residual_currency
        else:
            amount = self.get_recommend_payment(lines).amount
        return abs(amount), mode

    def _get_batches(self):
        self.ensure_one()

        lines = self.line_ids._origin
        sale_order = self.sale_order_id._origin

        if lines:
            if len(lines.company_id.root_id) > 1:
                raise UserError(_("You can't create payments for entries belonging to different companies."))
            if not lines:
                raise UserError(_("You can't open the register payment wizard without at least one receivable/payable line."))

            batches = defaultdict(lambda: {'lines': self.env['account.move.line']})
            banks_per_partner = defaultdict(lambda: {'inbound': set(), 'outbound': set()})
            for line in lines:
                batch_key = self._get_line_batch_key(line)
                vals = batches[frozendict(batch_key)]
                vals['payment_values'] = batch_key
                vals['lines'] += line
                banks_per_partner[batch_key['partner_id']]['inbound' if line.balance > 0.0 else 'outbound'].add(
                    batch_key['partner_bank_id']
                )

            partner_unique_inbound = {p for p, b in banks_per_partner.items() if len(b['inbound']) == 1}
            partner_unique_outbound = {p for p, b in banks_per_partner.items() if len(b['outbound']) == 1}

            # Compute 'payment_type'.
            batch_vals = []
            seen_keys = set()
            for i, key in enumerate(list(batches)):
                if key in seen_keys:
                    continue
                vals = batches[key]
                lines = vals['lines']
                merge = (
                        batch_key['partner_id'] in partner_unique_inbound
                        and batch_key['partner_id'] in partner_unique_outbound
                )
                if merge:
                    for other_key in list(batches)[i + 1:]:
                        if other_key in seen_keys:
                            continue
                        other_vals = batches[other_key]
                        if all(
                                other_vals['payment_values'][k] == v
                                for k, v in vals['payment_values'].items()
                                if k not in ('partner_bank_id', 'payment_type')
                        ):
                            # add the lines in this batch and mark as seen
                            lines += other_vals['lines']
                            seen_keys.add(other_key)
                balance = sum(lines.mapped('balance'))
                vals['payment_values']['payment_type'] = 'inbound' if balance > 0.0 else 'outbound'
                if merge:
                    partner_banks = banks_per_partner[batch_key['partner_id']]
                    vals['partner_bank_id'] = partner_banks[vals['payment_values']['payment_type']]
                    vals['lines'] = lines
                batch_vals.append(vals)
            return batch_vals
        if sale_order:
            recommend_payment = self.get_recommend_payment(sale_order)
            if not recommend_payment:
                raise UserError(_("No recommended payment information found for the sale order."))

            partner_bank_id = recommend_payment.partner_bank_ids and recommend_payment.partner_bank_ids[0].id or False
            if not partner_bank_id:
                raise UserError(_("The sale order does not have any associated partner bank account."))

            batch_vals = {
                'lines': sale_order,
                'payment_values': {
                    'account_id': sale_order.partner_id.property_account_receivable_id.id or False,
                    'currency_id': sale_order.currency_id.id or False,
                    'partner_id': sale_order.partner_id.id or False,
                    'partner_bank_id': partner_bank_id,
                    'partner_type': 'customer',
                    'payment_type': 'inbound',
                },
                # 'lines': self.env['account.move.line'],  # Initialize with empty lines for completeness
            }

            # Additional validation for critical fields
            if not batch_vals['payment_values']['account_id']:
                raise UserError(_("The customer does not have a configured receivable account."))
            if not batch_vals['payment_values']['currency_id']:
                raise UserError(_("The sale order does not have a valid currency configured."))

            return [batch_vals]

    @api.model
    def _get_wizard_values_from_batch(self, batch_result):
        ''' Extract values from the batch passed as parameter (see '_get_batches')
        to be mounted in the wizard view.
        :param batch_result:    A batch returned by '_get_batches'.
        :return:                A dictionary containing valid fields
        '''
        payment_values = batch_result['payment_values']
        lines = batch_result['lines']
        company = lines[0].company_id._accessible_branches()[:1]

        # nếu lines không phải là sale.order
        if not isinstance(lines[0], models.Model) or lines[0]._name != 'sale.order':
            source_amount = abs(sum(lines.mapped('amount_residual')))
            if payment_values['currency_id'] == company.currency_id.id:
                source_amount_currency = source_amount
            else:
                source_amount_currency = abs(sum(lines.mapped('amount_residual_currency')))
        else:
            recommend_payment = self.get_recommend_payment(lines)
            source_amount = abs(sum(recommend_payment.mapped('amount')))
            source_amount_currency = abs(sum(recommend_payment.mapped('amount')))

        return {
            'company_id': company.id,
            'partner_id': payment_values['partner_id'],
            'partner_type': payment_values['partner_type'],
            'payment_type': payment_values['payment_type'],
            'source_currency_id': payment_values['currency_id'],
            'source_amount': source_amount,
            'source_amount_currency': source_amount_currency,
        }

    @api.model
    def default_get(self, fields_list):
        """
        Thiết lập giá trị mặc định cho wizard Account Payment Register.
        """
        res = {'payment_date': fields.Date.context_today(self), 'writeoff_label': 'Write-Off'}

        if 'line_ids' in fields_list and 'line_ids' not in res:

            # Retrieve moves to pay from the context.
            if self._context.get('active_model') == 'sale.order' or self._context.get('active_model') == 'recommend.payment':
                sale_orders = self.env['sale.order'].browse(self._context.get('active_ids', []))
                recommend_payment = self.env['recommend.payment'].browse(self._context.get('recommend_payment_id', []))

                if not sale_orders:
                    raise UserError(_("No Sale Order found to register payment."))

                # Lọc các Sale Orders hợp lệ (đã xác nhận hoặc hoàn thành)
                valid_orders = sale_orders.filtered(lambda so: so.state in ('sale', 'done'))
                if not valid_orders:
                    raise UserError(_("No valid Sale Order to register payment."))

                sale_order = sale_orders[0]

                # Gán các giá trị mặc định cho wizard
                res.update({
                    'sale_order_id': sale_order.id,
                    'account_id': sale_order.partner_id.property_account_receivable_id.id,
                    'amount': recommend_payment.amount if recommend_payment else sale_order.amount_total,
                    'payment_date': fields.Date.context_today(self),
                    'journal_id': self.env['account.journal'].search([('type', '=', 'bank')], limit=1).id,
                })

                # Xoá yêu cầu line_ids (không cần account.move.line)
                res.pop('line_ids', None)

                return res
            if self._context.get('active_model') == 'account.move':
                lines = self.env['account.move'].browse(self._context.get('active_ids', [])).line_ids
            elif self._context.get('active_model') == 'account.move.line':
                lines = self.env['account.move.line'].browse(self._context.get('active_ids', []))
            else:
                raise UserError(_(
                    "The register payment wizard should only be called on account.move or account.move.line records."
                ))

            if 'journal_id' in res and not self.env['account.journal'].browse(res['journal_id']).filtered_domain([
                *self.env['account.journal']._check_company_domain(lines.company_id),
                ('type', 'in', ('bank', 'cash')),
            ]):
                # default can be inherited from the list view, should be computed instead
                del res['journal_id']

            # Keep lines having a residual amount to pay.
            available_lines = self.env['account.move.line']
            valid_account_types = self.env['account.payment']._get_valid_payment_account_types()
            sale_order = lines[0].sale_line_ids[0].order_id if lines and lines[0].sale_line_ids else None
            print("rtyuiopafbd", sale_order)
            if sale_order:
                res['sale_order_id'] = sale_order.id
            for line in lines:
                if line.move_id.state != 'posted':
                    raise UserError(_("You can only register payment for posted journal entries."))

                if line.account_type not in valid_account_types:
                    continue
                if line.currency_id:
                    if line.currency_id.is_zero(line.amount_residual_currency):
                        continue
                else:
                    if line.company_currency_id.is_zero(line.amount_residual):
                        continue
                available_lines |= line

            # Check.
            if not available_lines:
                raise UserError(_("You can't register a payment because there is nothing left to pay on the selected journal items."))
            if len(lines.company_id.root_id) > 1:
                raise UserError(_("You can't create payments for entries belonging to different companies."))
            if len(set(available_lines.mapped('account_type'))) > 1:
                raise UserError(_("You can't register payments for journal items being either all inbound, either all outbound."))

            res['line_ids'] = [(6, 0, available_lines.ids)]

        return res

    def action_create_payments(self):
        rec = super().action_create_payments()
        recommend = self.env['recommend.payment'].browse(self._context.get('recommend_payment_id', []))
        recommend.action_confirm_payment(self.payment_date)
        return rec

    # def _create_payment_vals_from_wizard(self, batch_result):
    #     vals = super()._create_payment_vals_from_wizard(batch_result)
    #     recommend = self.env['recommend.payment'].browse(self._context.get('recommend_payment_id', []))
    #     vals['recommend_payment_id'] = recommend.id
    #     return vals

    def _create_payment_vals_from_wizard(self, batch_result):
        recommend = self.env['recommend.payment'].browse(self._context.get('recommend_payment_id', []))
        payment_vals = {
            'date': self.payment_date,
            'amount': self.amount,
            'payment_type': self.payment_type,
            'partner_type': self.partner_type,
            'ref': self.communication,
            'journal_id': self.journal_id.id,
            'company_id': self.company_id.id,
            'currency_id': self.currency_id.id,
            'partner_id': self.partner_id.id,
            'partner_bank_id': self.partner_bank_id.id,
            'payment_method_line_id': self.payment_method_line_id.id,
            'destination_account_id': self.line_ids[0].account_id.id if self.line_ids else self.account_id.id,
            'write_off_line_vals': [],
            'recommend_payment_id': recommend.id,
            'sale_order_id': self.sale_order_id.id
        }

        if self.payment_difference_handling == 'reconcile':
            if self.early_payment_discount_mode:
                epd_aml_values_list = []
                for aml in batch_result['lines']:
                    if aml.move_id._is_eligible_for_early_payment_discount(self.currency_id, self.payment_date):
                        epd_aml_values_list.append({
                            'aml': aml,
                            'amount_currency': -aml.amount_residual_currency,
                            'balance': aml.currency_id._convert(-aml.amount_residual_currency, aml.company_currency_id, date=self.payment_date),
                        })

                open_amount_currency = self.payment_difference * (-1 if self.payment_type == 'outbound' else 1)
                open_balance = self.currency_id._convert(open_amount_currency, self.company_id.currency_id, self.company_id, self.payment_date)
                early_payment_values = self.env['account.move']._get_invoice_counterpart_amls_for_early_payment_discount(epd_aml_values_list, open_balance)
                for aml_values_list in early_payment_values.values():
                    payment_vals['write_off_line_vals'] += aml_values_list

            elif not self.currency_id.is_zero(self.payment_difference):

                if self.writeoff_is_exchange_account:
                    # Force the rate when computing the 'balance' only when the payment has a foreign currency.
                    # If not, the rate is forced during the reconciliation to put the difference directly on the
                    # exchange difference.
                    if self.currency_id != self.company_currency_id:
                        payment_vals['force_balance'] = sum(batch_result['lines'].mapped('amount_residual'))
                else:
                    if self.payment_type == 'inbound':
                        # Receive money.
                        write_off_amount_currency = self.payment_difference
                    else:  # if self.payment_type == 'outbound':
                        # Send money.
                        write_off_amount_currency = -self.payment_difference

                    payment_vals['write_off_line_vals'].append({
                        'name': self.writeoff_label,
                        'account_id': self.writeoff_account_id.id,
                        'partner_id': self.partner_id.id,
                        'currency_id': self.currency_id.id,
                        'amount_currency': write_off_amount_currency,
                        'balance': self.currency_id._convert(write_off_amount_currency, self.company_id.currency_id, self.company_id, self.payment_date),
                    })

        return payment_vals
