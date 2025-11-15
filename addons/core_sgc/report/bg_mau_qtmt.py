# Part of Odoo. See LICENSE file for full copyright and licensing details.

import re
import logging

from odoo import api, fields, models

to_19 = ( u'không', u'một', u'hai', u'ba', u'bốn', u'năm', u'sáu',
          u'bảy', u'tám', u'chín', u'mười', u'mười một', u'mười hai', u'mười ba',
          u'mười bốn', u'mười lăm', u'mười sáu', u'mười bảy', u'mười tám', u'mười chín' )
tens  = ( u'hai mươi', u'ba mươi', u'bốn mươi', u'năm mươi', u'sáu mươi', u'bảy mươi', u'tám mươi', u'chín mươi')
denom = ( '',
          u'nghìn', u'triệu', u'tỷ', u'nghìn tỷ', u'trăm nghìn tỷ')

from odoo.tools.misc import formatLang

_logger = logging.getLogger(__name__)

class ReportBGMAUQTMTT(models.AbstractModel):
    _name = 'report.biz_client_hsevn.report_bg_mau_atmt_view'
    _description = 'BG MAU QTMT'

    def _convert_nn(self,val):
        if val>0 and val <= 9:
            return '' + to_19[val]
        if (val > 9 and val < 20) or val==0:
            return  to_19[val]
        for (dcap, dval) in ((k, 20 + (10 * v)) for (v, k) in enumerate(tens)):
            if dval + 10 > val:
                if val % 10:
                    a = u'lăm'
                    if to_19[val % 10] == u'một':
                        a = u'mốt'
                    else:
                        a = to_19[val % 10]
                    return dcap + ' ' + a
                return dcap
    
    def vietnam_number(self,val):
        if val < 100:
            return self._convert_nn(val)
        if val < 1000:
            return self._convert_nnn(val)
        for (didx, dval) in ((v - 1, 1000 ** v) for v in range(len(denom))):
            if dval > val:
                mod = 1000 ** didx
                l = val // mod
                r = val - (l * mod)
                ret = self._convert_nnn(l) + ' ' + denom[didx]
                tmp = u''
                if r > 0:
                    if r < 100:
                        tmp = u'lẻ '
                    ret = ret + ' ' + (tmp if tmp else '') + self.vietnam_number(r)
                return ret
    
    def _convert_nnn(self,val):
        word = ''
        tmp = ''
        (mod, rem) = (val % 100, val // 100)
        if rem > 0:
            word = to_19[rem] + u' trăm'
            if mod > 0:
                word = word + ' '
            if mod < 10:
                tmp = u'lẻ '
        if mod > 0:
            word = word + ' ' + (tmp or '') + self._convert_nn(mod)
        return word

    def amount_to_text(self, number):
        number = abs(number)
        number = '%.2f' % number
        list = str(number).split('.')
        start_word = self.vietnam_number(int(list[0])).strip()
        final_result = (start_word[0].upper() + start_word[1:] + u' đồng') if start_word else u'Không đồng'
        return final_result

    def format_float_number(self, number):
        number_format = '0'
        if number:
            if number % 1 == 0:
                number_format = "{:,.0f}".format(number).replace(',','.')
            else:
                number_format = "{:,.2f}".format(number)
                list = number_format.split('.')
                number_format = '%s,%s' % (list[0].replace(',','.'), list[1])
        return number_format 

    def get_company_address(self, company):
        address = ''
        if company:
            if company.street:
                address += company.street
            if company.street2:
                address += len(address) > 0 and ', ' + company.street2 or company.street2
            if company.city:
                address += len(address) > 0 and ', ' + company.city or company.city
            if company.state_id:
                address += len(address) > 0 and ', ' + company.state_id.name or company.state_id.name
            if company.country_id:
                address += len(address) > 0 and ', ' + company.country_id.name or company.country_id.name
        return address

    def get_lines(self, doc):
        total = 0
        lines = {}
        merge = '/'
        for line in doc.order_line.filtered(lambda x: x.display_type != 'line_note'):

            if line.display_type == 'line_section':
                merge = line.name

            if merge not in lines:
                lines[merge] = {
                    'lines': [line],
                    'total': line.price_subtotal or 0,
                }
            else:
                lines[merge]['total'] += line.price_subtotal
                lines[merge]['lines'].append(line)

        return lines

    def intToRoman(self,num):
        # Storing roman values of digits from 0-9
        # when placed at different places
        m = ["", "M", "MM", "MMM"]
        c = ["", "C", "CC", "CCC", "CD", "D",
             "DC", "DCC", "DCCC", "CM "]
        x = ["", "X", "XX", "XXX", "XL", "L",
             "LX", "LXX", "LXXX", "XC"]
        i = ["", "I", "II", "III", "IV", "V",
             "VI", "VII", "VIII", "IX"]
      
        # Converting to roman
        thousands = m[num // 1000]
        hundreds = c[(num % 1000) // 100]
        tens = x[(num % 100) // 10]
        ones = i[num % 10]
      
        ans = (thousands + hundreds +
               tens + ones)
      
        return ans

    def get_tax(self, doc):
        tax = False
        for line in doc.order_line:
            if line.tax_id:
                tax = line.tax_id[0]
                break
        return tax and int(tax.amount) or ''

    def get_line_tax(self, order):
        currency = order.currency_id or order.company_id.currency_id
        order_lines = order.order_line.filtered(lambda x: not x.display_type)

        tax_totals = self.env['account.tax']._prepare_tax_totals(
            [x._convert_to_tax_base_line_dict() for x in order_lines],
            currency,
        )
        tax = order_lines.mapped('tax_id')
        groups_by_subtotal = tax_totals.get('groups_by_subtotal', [])
        if order.customer_discount:
            amount_tax = 0
            if 'groups_by_subtotal' in tax_totals:
                for name, groups in tax_totals['groups_by_subtotal'].items():
                    for group in groups:
                        search_tax = self.env['account.tax'].sudo().search([('tax_group_id','=',group['tax_group_id']),('id','in',tax.ids)],limit=1)
                        group['customer_discount'] = order.customer_discount
                        total = sum(order_lines.filtered(lambda x: search_tax.id in x.tax_id.ids).mapped('price_subtotal'))
                        try:
                            group['tax_group_amount'] = ((total\
                                                        - (order.customer_discount/tax_totals['amount_untaxed']*total))*search_tax.amount)/100
                        except ZeroDivisionError:
                            group['tax_group_amount'] = 0

        groups_by_subtotal = tax_totals.get('groups_by_subtotal', [])
        values = groups_by_subtotal and list(groups_by_subtotal.values()) or []
        return values and values[0] or []

    def get_total(self, order):
        currency = order.currency_id or order.company_id.currency_id
        order_lines = order.order_line.filtered(lambda x: not x.display_type)

        tax_totals = self.env['account.tax']._prepare_tax_totals(
            [x._convert_to_tax_base_line_dict() for x in order_lines],
            currency,
        )
        tax = order_lines.mapped('tax_id')
        groups_by_subtotal = tax_totals.get('groups_by_subtotal', [])
        if order.customer_discount:
            amount_tax = 0
            if 'groups_by_subtotal' in tax_totals:
                for name, groups in tax_totals['groups_by_subtotal'].items():
                    for group in groups:
                        search_tax = self.env['account.tax'].sudo().search([('tax_group_id','=',group['tax_group_id']),('id','in',tax.ids)],limit=1)
                        group['customer_discount'] = order.customer_discount
                        total = sum(order_lines.filtered(lambda x: search_tax.id in x.tax_id.ids).mapped('price_subtotal'))
                        _logger.warning('check total: %s',total)
                        try:
                            group['tax_group_amount'] = ((total - (order.customer_discount/tax_totals['amount_untaxed']*total))*search_tax.amount)/100
                        except ZeroDivisionError:
                            group['tax_group_amount'] = 0
                        amount_tax += group['tax_group_amount']
                amount_total = order.amount_untaxed + amount_tax
                return amount_total
        _logger.warning('check if: %s, %s, ,%s',order.amount_total,order,order.amount_untaxed)
        return order.amount_total


    @api.model
    def _get_report_values(self, docids, data=None):
        return {
            'doc_ids' : docids,
            'doc_model' : self.env['sale.order'],
            'docs' : self.env['sale.order'].browse(docids),
            'format_float_number': self.format_float_number,
            'get_company_address': self.get_company_address,
            'get_lines': self.get_lines,
            'intToRoman': self.intToRoman,
            'amount_to_text': self.amount_to_text,
            'get_tax': self.get_tax,
            'get_line_tax': self.get_line_tax,
            'get_total': self.get_total
        }
