# -*- coding: utf-8 -*-
from odoo import api, fields, models, _, Command
from odoo.tools.float_utils import float_round


class AccountTax(models.Model):
    _inherit = 'account.tax'

    @api.model
    def _compute_taxes_for_single_line(self, base_line, handle_price_include=True, include_caba_tags=False, early_pay_discount_computation=None, early_pay_discount_percentage=None):

        to_update_vals, tax_values_list = super()._compute_taxes_for_single_line(base_line, handle_price_include=handle_price_include, include_caba_tags=include_caba_tags,
                                                                                 early_pay_discount_computation=early_pay_discount_computation,
                                                                                 early_pay_discount_percentage=early_pay_discount_percentage)

        if 'frequency' in base_line and to_update_vals:
            to_update_vals['price_subtotal'] = to_update_vals['price_subtotal'] * base_line['frequency']
            to_update_vals['price_total'] = to_update_vals['price_total'] * base_line['frequency']
        if 'frequency' in base_line and tax_values_list:
            for idx, tax_values in enumerate(tax_values_list, 0):
                tax_values_list[idx]['amount'] = tax_values['amount'] * base_line['frequency']
                tax_values_list[idx]['base'] = tax_values['base'] * base_line['frequency']
                tax_values_list[idx]['base_amount_currency'] = tax_values['base_amount_currency'] * base_line['frequency']
                tax_values_list[idx]['base_amount'] = tax_values['base_amount'] * base_line['frequency']
                tax_values_list[idx]['tax_amount_currency'] = tax_values['tax_amount_currency'] * base_line['frequency']
                tax_values_list[idx]['tax_amount'] = tax_values['tax_amount'] * base_line['frequency']

        return to_update_vals, tax_values_list


    def compute_all(self, price_unit, currency=None, quantity=1.0, product=None, partner=None, is_refund=False, handle_price_include=True, include_caba_tags=False, frequency=None, fixed_multiplicator=1):
        if not self:
            company = self.env.company
        else:
            company = self[0].company_id._accessible_branches()[:1]

        # 1) Flatten the taxes.
        taxes, groups_map = self.flatten_taxes_hierarchy(create_map=True)

        # 2) Deal with the rounding methods
        if not currency:
            currency = company.currency_id

        prec = currency.rounding

        round_tax = False if company.tax_calculation_rounding_method == 'round_globally' else True
        if 'round' in self.env.context:
            round_tax = bool(self.env.context['round'])

        if not round_tax:
            prec *= 1e-5

        def recompute_base(base_amount, incl_tax_amounts):
            """ Recompute the new base amount based on included fixed/percent amounts and the current base amount. """
            fixed_amount = incl_tax_amounts['fixed_amount']
            division_amount = sum(tax_factor for _i, tax_factor in incl_tax_amounts['division_taxes'])
            percent_amount = sum(tax_factor for _i, tax_factor in incl_tax_amounts['percent_taxes'])

            if company.country_code == 'IN':
                # For the indian case, when facing two percent price-included taxes having the same percentage,
                # both need to produce the same tax amounts. To do that, the tax amount of those taxes are computed
                # directly during the first traveling in reversed order.
                total_tax_amount = 0.0
                for i, tax_factor in incl_tax_amounts['percent_taxes']:
                    tax_amount = float_round(base * tax_factor / (100 + percent_amount), precision_rounding=prec)
                    total_tax_amount += tax_amount
                    cached_tax_amounts[i] = tax_amount
                    fixed_amount += tax_amount
                for i, tax_factor in incl_tax_amounts['percent_taxes']:
                    cached_base_amounts[i] = base - total_tax_amount
                percent_amount = 0.0

            incl_tax_amounts.update({
                'percent_taxes': [],
                'division_taxes': [],
                'fixed_amount': 0.0,
            })

            return (base_amount - fixed_amount) / (1.0 + percent_amount / 100.0) * (100 - division_amount) / 100

        if frequency and frequency > 0:
            base = price_unit * quantity * frequency
        else:
            base = price_unit * quantity

        if self._context.get('round_base', True):
            base = currency.round(base)

        sign = 1
        if currency.is_zero(base):
            sign = -1 if fixed_multiplicator < 0 else 1
        elif base < 0:
            sign = -1
            base = -base

        # Store the totals to reach when using price_include taxes (only the last price included in row)
        total_included_checkpoints = {}
        i = len(taxes) - 1
        store_included_tax_total = True
        # Keep track of the accumulated included fixed/percent amount.
        incl_tax_amounts = {
            'percent_taxes': [],
            'division_taxes': [],
            'fixed_amount': 0.0,
        }
        # Store the tax amounts we compute while searching for the total_excluded
        cached_base_amounts = {}
        cached_tax_amounts = {}
        is_base_affected = True
        if handle_price_include:
            for tax in reversed(taxes):
                tax_repartition_lines = (
                        is_refund
                        and tax.refund_repartition_line_ids
                        or tax.invoice_repartition_line_ids
                ).filtered(lambda x: x.repartition_type == "tax")
                sum_repartition_factor = sum(tax_repartition_lines.mapped("factor"))

                if tax.include_base_amount and is_base_affected:
                    base = recompute_base(base, incl_tax_amounts)
                    store_included_tax_total = True
                if self._context.get('force_price_include', tax.price_include):
                    if tax.amount_type == 'percent':
                        incl_tax_amounts['percent_taxes'].append((i, tax.amount * sum_repartition_factor))
                    elif tax.amount_type == 'division':
                        incl_tax_amounts['division_taxes'].append((i, tax.amount * sum_repartition_factor))
                    elif tax.amount_type == 'fixed':
                        incl_tax_amounts['fixed_amount'] = abs(quantity) * tax.amount * sum_repartition_factor * abs(fixed_multiplicator)
                    else:
                        # tax.amount_type == other (python)
                        tax_amount = tax._compute_amount(base, sign * price_unit, quantity, product, partner, fixed_multiplicator)
                        tax_amount = float_round(tax_amount, precision_rounding=prec)
                        incl_tax_amounts['fixed_amount'] += tax_amount
                        # Avoid unecessary re-computation
                        cached_tax_amounts[i] = tax_amount
                    # In case of a zero tax, do not store the base amount since the tax amount will
                    # be zero anyway. Group and Python taxes have an amount of zero, so do not take
                    # them into account.
                    if store_included_tax_total and (
                            tax.amount or tax.amount_type not in ("percent", "division", "fixed")
                    ):
                        total_included_checkpoints[i] = base
                        store_included_tax_total = False
                i -= 1
                is_base_affected = tax.is_base_affected

        total_excluded = recompute_base(base, incl_tax_amounts)
        if self._context.get('round_base', True):
            total_excluded = currency.round(total_excluded)

        base = total_included = total_void = total_excluded

        skip_checkpoint = False

        product_tag_ids = product.sudo().account_tag_ids.ids if product else []

        taxes_vals = []
        i = 0
        cumulated_tax_included_amount = 0
        for tax in taxes:
            price_include = self._context.get('force_price_include', tax.price_include)

            if price_include and i in cached_base_amounts:
                tax_base_amount = cached_base_amounts[i]
            elif price_include or tax.is_base_affected:
                tax_base_amount = base
            else:
                tax_base_amount = total_excluded

            tax_repartition_lines = (is_refund and tax.refund_repartition_line_ids or tax.invoice_repartition_line_ids).filtered(lambda x: x.repartition_type == 'tax')
            sum_repartition_factor = sum(tax_repartition_lines.mapped('factor'))

            # compute the tax_amount
            if price_include and i in cached_tax_amounts:
                tax_amount = cached_tax_amounts[i]
            elif not skip_checkpoint and price_include and total_included_checkpoints.get(i) is not None and sum_repartition_factor != 0:
                # We know the total to reach for that tax, so we make a substraction to avoid any rounding issues
                tax_amount = total_included_checkpoints[i] - (base + cumulated_tax_included_amount)
                cumulated_tax_included_amount = 0
            else:
                tax_amount = tax.with_context(force_price_include=False)._compute_amount(
                    tax_base_amount, sign * price_unit, quantity, product, partner, fixed_multiplicator)

            # Round the tax_amount multiplied by the computed repartition lines factor.
            tax_amount = float_round(tax_amount, precision_rounding=prec)
            factorized_tax_amount = float_round(tax_amount * sum_repartition_factor, precision_rounding=prec)

            if price_include and total_included_checkpoints.get(i) is None:
                cumulated_tax_included_amount += factorized_tax_amount

            # If the tax affects the base of subsequent taxes, its tax move lines must
            # receive the base tags and tag_ids of these taxes, so that the tax report computes
            # the right total
            subsequent_taxes = self.env['account.tax']
            subsequent_tags = self.env['account.account.tag']
            if tax.include_base_amount:
                subsequent_taxes = taxes[i + 1:].filtered('is_base_affected')

                taxes_for_subsequent_tags = subsequent_taxes

                if not include_caba_tags:
                    taxes_for_subsequent_tags = subsequent_taxes.filtered(lambda x: x.tax_exigibility != 'on_payment')

                subsequent_tags = taxes_for_subsequent_tags.get_tax_tags(is_refund, 'base')

            repartition_line_amounts = [float_round(tax_amount * line.factor, precision_rounding=prec) for line in tax_repartition_lines]
            total_rounding_error = float_round(factorized_tax_amount - sum(repartition_line_amounts), precision_rounding=prec)
            nber_rounding_steps = int(abs(total_rounding_error / currency.rounding))
            rounding_error = float_round(nber_rounding_steps and total_rounding_error / nber_rounding_steps or 0.0, precision_rounding=prec)

            for repartition_line, line_amount in zip(tax_repartition_lines, repartition_line_amounts):

                if nber_rounding_steps:
                    line_amount += rounding_error
                    nber_rounding_steps -= 1

                if not include_caba_tags and tax.tax_exigibility == 'on_payment':
                    repartition_line_tags = self.env['account.account.tag']
                else:
                    repartition_line_tags = repartition_line.tag_ids

                taxes_vals.append({
                    'id': tax.id,
                    'name': partner and tax.with_context(lang=partner.lang).name or tax.name,
                    'amount': sign * line_amount,
                    'base': float_round(sign * tax_base_amount, precision_rounding=prec),
                    'sequence': tax.sequence,
                    'account_id': repartition_line._get_aml_target_tax_account(force_caba_exigibility=include_caba_tags).id,
                    'analytic': tax.analytic,
                    'use_in_tax_closing': repartition_line.use_in_tax_closing,
                    'price_include': price_include,
                    'tax_exigibility': tax.tax_exigibility,
                    'tax_repartition_line_id': repartition_line.id,
                    'group': groups_map.get(tax),
                    'tag_ids': (repartition_line_tags + subsequent_tags).ids + product_tag_ids,
                    'tax_ids': subsequent_taxes.ids,
                })

                if not repartition_line.account_id:
                    total_void += line_amount

            # Affect subsequent taxes
            if tax.include_base_amount:
                base += factorized_tax_amount
                if not price_include:
                    skip_checkpoint = True

            total_included += factorized_tax_amount
            i += 1

        base_taxes_for_tags = taxes
        if not include_caba_tags:
            base_taxes_for_tags = base_taxes_for_tags.filtered(lambda x: x.tax_exigibility != 'on_payment')

        base_rep_lines = base_taxes_for_tags.mapped(is_refund and 'refund_repartition_line_ids' or 'invoice_repartition_line_ids').filtered(lambda x: x.repartition_type == 'base')

        return {
            'base_tags': base_rep_lines.tag_ids.ids + product_tag_ids,
            'taxes': taxes_vals,
            'total_excluded': sign * total_excluded,
            'total_included': sign * currency.round(total_included),
            'total_void': sign * total_void,
        }

    # @api.model
    # def _compute_taxes_for_single_line(self, base_line, handle_price_include=True, include_caba_tags=False, early_pay_discount_computation=None, early_pay_discount_percentage=None):
    #     orig_price_unit_after_discount = base_line['price_unit'] * (1 - (base_line['discount'] / 100.0))
    #     price_unit_after_discount = orig_price_unit_after_discount
    #     taxes = base_line['taxes']._origin
    #     currency = base_line['currency'] or self.env.company.currency_id
    #     rate = base_line['rate']
    #
    #     if early_pay_discount_computation in ('included', 'excluded'):
    #         remaining_part_to_consider = (100 - early_pay_discount_percentage) / 100.0
    #         price_unit_after_discount = remaining_part_to_consider * price_unit_after_discount
    #
    #     if taxes:
    #         taxes_res = taxes.with_context(**base_line['extra_context']).compute_all(
    #             price_unit_after_discount,
    #             currency=currency,
    #             quantity=base_line['quantity'],
    #             product=base_line['product'],
    #             partner=base_line['partner'],
    #             is_refund=base_line['is_refund'],
    #             handle_price_include=base_line['handle_price_include'],
    #             include_caba_tags=include_caba_tags,
    #             frequency=base_line['frequency'],
    #         )
    #
    #         to_update_vals = {
    #             'tax_tag_ids': [Command.set(taxes_res['base_tags'])],
    #             'price_subtotal': taxes_res['total_excluded'],
    #             'price_total': taxes_res['total_included'],
    #         }
    #
    #         if early_pay_discount_computation == 'excluded':
    #             new_taxes_res = taxes.with_context(**base_line['extra_context']).compute_all(
    #                 orig_price_unit_after_discount,
    #                 currency=currency,
    #                 quantity=base_line['quantity'],
    #                 product=base_line['product'],
    #                 partner=base_line['partner'],
    #                 is_refund=base_line['is_refund'],
    #                 handle_price_include=base_line['handle_price_include'],
    #                 include_caba_tags=include_caba_tags,
    #                 frequency=base_line['frequency'],
    #             )
    #             for tax_res, new_taxes_res in zip(taxes_res['taxes'], new_taxes_res['taxes']):
    #                 delta_tax = new_taxes_res['amount'] - tax_res['amount']
    #                 tax_res['amount'] += delta_tax
    #                 to_update_vals['price_total'] += delta_tax
    #
    #         tax_values_list = []
    #         for tax_res in taxes_res['taxes']:
    #             tax_amount = tax_res['amount'] / rate
    #             if self.company_id.tax_calculation_rounding_method == 'round_per_line':
    #                 tax_amount = currency.round(tax_amount)
    #             tax_rep = self.env['account.tax.repartition.line'].browse(tax_res['tax_repartition_line_id'])
    #             tax_values_list.append({
    #                 **tax_res,
    #                 'tax_repartition_line': tax_rep,
    #                 'base_amount_currency': tax_res['base'],
    #                 'base_amount': currency.round(tax_res['base'] / rate),
    #                 'tax_amount_currency': tax_res['amount'],
    #                 'tax_amount': tax_amount,
    #             })
    #
    #     else:
    #         price_subtotal = currency.round(price_unit_after_discount * base_line['quantity'])
    #         to_update_vals = {
    #             'tax_tag_ids': [Command.clear()],
    #             'price_subtotal': price_subtotal,
    #             'price_total': price_subtotal,
    #         }
    #         tax_values_list = []
    #
    #     return to_update_vals, tax_values_list

