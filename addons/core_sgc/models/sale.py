# -*- coding: utf-8 -*-
from odoo import api, fields, models, _, Command
import logging
from odoo.osv import expression
from odoo.tools.float_utils import float_round
from odoo.exceptions import UserError, ValidationError, AccessError
from odoo.tools.misc import formatLang
from odoo.tools.image import image_data_uri
from itertools import groupby

from collections import defaultdict
import math
import re
import json

# Lib QR-Code
import qrcode
from io import BytesIO
import base64

_logger = logging.getLogger(__name__)

to_19 = (u'không', u'một', u'hai', u'ba', u'bốn', u'năm', u'sáu',
         u'bảy', u'tám', u'chín', u'mười', u'mười một', u'mười hai', u'mười ba',
         u'mười bốn', u'mười lăm', u'mười sáu', u'mười bảy', u'mười tám', u'mười chín')
tens = (u'hai mươi', u'ba mươi', u'bốn mươi', u'năm mươi', u'sáu mươi', u'bảy mươi', u'tám mươi', u'chín mươi')
denom = ('',
         u'nghìn', u'triệu', u'tỷ', u'nghìn tỷ', u'trăm nghìn tỷ')


class SaleOrder(models.Model):
    _inherit = 'sale.order'

    customer_discount = fields.Float('Customer discount', compute="_compute_customer_discount", store=True)
    amount_before_discount = fields.Float('Amount before discount', compute="_compute_amount_before_discount", store=True)
    price_after_discount = fields.Float('Remaining price after discount')
    # amount_tax_after_discount = fields.Float('Amount tax', compute="_compute_price_after_discount", store=True)
    contact_id = fields.Many2one('res.partner', 'Contact person', store=True)
    partner_sale_ids = fields.Many2many(comodel_name='res.partner',
                                        relation='sale_order_partner_rel',
                                        column1='sale_order_id',
                                        column2='partner_id',
                                        string='Partners',
                                        compute="_compute_partner_ids",
                                        store=True  # Thêm vào nếu cần tìm kiếm
                                        )
    quote_content = fields.Char('Quote Content')
    have_frequency = fields.Boolean('Have Frequency?', default=False)
    contract_count = fields.Integer('Contract Count', compute="_compute_contract_count")
    amount_total = fields.Monetary(string="Total", store=True, compute='_compute_amounts', tracking=False)
    # sale_order_template_id = fields.Many2one(compute=False)

    signed_contract_ids = fields.One2many('signed.contract', 'order_id')

    is_signed_contract_state = fields.Boolean(compute='compute_signed_contract_state', store=True)
    customer_code = fields.Char('Customer Code', related="partner_id.customer_code")

    # sampling_record_count = fields.Integer('Sapmling Record Count',compute="_compute_sampling_record_count")
    team_leader_id = fields.Many2one('res.users', 'Team Leader', related='team_id.user_id', readonly=True, store=True)
    crm_area_id = fields.Many2one('crm.area', 'Department name')
    compute_crm_area = fields.Char(compute='_compute_crm_area')
    area_director_id = fields.Many2one('res.users', 'Department Manager', related='crm_area_id.director_id', readonly=True, store=True)

    team_ids_domain = fields.Many2many(
        'crm.team', compute='_compute_team_ids_domain')
    # overide
    team_id = fields.Many2one('crm.team', domain='[("id", "in", team_ids_domain),"|", ("company_id", "=", False), ("company_id", "=", company_id)]')
    recommend_payment_count = fields.Integer('Recommend Payment Count', compute="_compute_recommend_payment_count")

    # Generate QR-Code
    order_qr_code = fields.Binary('QR Code', compute='_compute_qr_code_for_pdf')

    expense_id = fields.Many2one('hr.expense', string='Expense', copy=True)

    @api.onchange('partner_id')
    def onchange_partner_id(self):
        for rec in self:
            if rec.partner_id:
                rec.contact_id = rec.partner_id
            else:
                rec.contact_id = False

    def get_signed_contract(self, order_id):
        if order_id:
            search_contract = self.env['signed.contract'].search([('order_id', '=', order_id)])
            return search_contract
        return False

    def _compute_recommend_payment_count(self):
        for res in self:
            search_recommend_payment = self.env['recommend.payment'].search([('order_id', '=', res.id)])
            res.recommend_payment_count = len(search_recommend_payment)

    def action_view_recommend_payment_ids(self):
        result = {
            "type": "ir.actions.act_window",
            "res_model": "recommend.payment",
            "name": _("Recommend payment"),
            'view_mode': 'tree,form',
            'domain': [('order_id', '=', self.id)],
            'context': {
                'default_order_id': self.id,
            }
        }
        return result

    @api.depends('partner_id', 'partner_id.child_ids')
    def _compute_partner_ids(self):
        for res in self:
            array = []
            res.partner_sale_ids = []
            if res.partner_id:
                array.append(res.partner_id.id)
                if res.partner_id.child_ids:
                    for x in res.partner_id.child_ids:
                        array.append(x.id)
            res.partner_sale_ids = [(6, 0, array)]

    @api.depends('crm_area_id', 'crm_area_id.leader_ids')
    def _compute_team_ids_domain(self):
        for lead in self:
            team_ids = self.env['crm.team'].search([])
            if lead.crm_area_id and lead.crm_area_id.leader_ids:
                team_ids = self.env['crm.team'].search([('user_id', 'in', lead.crm_area_id.leader_ids.ids)])

            lead.team_ids_domain = team_ids.ids

    @api.depends('order_line', 'order_line.price_unit')
    def _compute_customer_discount(self):
        for order in self:
            order_lines = order.order_line.filtered(lambda x: not x.display_type and x.price_unit < 0)
            order.customer_discount = sum(order_lines.mapped('price_unit'))

    @api.depends('order_line', 'order_line.price_subtotal', 'order_line.price_unit')
    def _compute_amount_before_discount(self):
        for order in self:
            order_lines = order.order_line.filtered(lambda x: not x.display_type and x.price_unit > 0)
            order.amount_before_discount = sum(order_lines.mapped('price_subtotal'))

    # @api.depends('amount_untaxed', 'customer_discount')
    # def _compute_price_after_discount(self):
    #     for order in self:
    #         order_lines = order.order_line.filtered(lambda x: not x.display_type)
    #         order.amount_untaxed = sum(order_lines.mapped('price_subtotal'))
    #         order.price_after_discount = order.amount_untaxed - order.customer_discount
    #         order.amount_tax_after_discount = order.amount_untaxed * order.customer_discount / 100

    # @api.depends('order_line.tax_id', 'order_line.price_unit', 'amount_total', 'amount_untaxed', 'currency_id', 'customer_discount', 'price_after_discount')
    # def _compute_tax_totals(self):
    #     for order in self:
    #         currency = order.currency_id or order.company_id.currency_id
    #         order_lines = order.order_line.filtered(lambda x: not x.display_type)
    #
    #         tax = order_lines.mapped('tax_id')
    #
    #         tax_totals = self.env['account.tax']._prepare_tax_totals(
    #             [x._convert_to_tax_base_line_dict() for x in order_lines],
    #             currency,
    #         )
    #         if order.customer_discount:
    #             amount_tax = 0
    #             if 'groups_by_subtotal' in tax_totals:
    #                 for name, groups in tax_totals['groups_by_subtotal'].items():
    #                     for group in groups:
    #                         search_tax = self.env['account.tax'].sudo().search([('tax_group_id', '=', group['tax_group_id']), ('id', 'in', tax.ids)], limit=1)
    #                         group['customer_discount'] = order.customer_discount
    #                         total = sum(order_lines.filtered(lambda x: search_tax.id in x.tax_id.ids).mapped('price_subtotal'))
    #                         try:
    #                             group['tax_group_amount'] = ((total \
    #                                                           - (order.customer_discount / tax_totals['amount_untaxed'] * total)) * search_tax.amount) / 100
    #                         except ZeroDivisionError:
    #                             group['tax_group_amount'] = 0
    #                         amount_tax += group['tax_group_amount']
    #
    #             amount_total = order.price_after_discount + amount_tax
    #             tax_totals['amount_total'] = amount_total
    #             tax_totals['formatted_amount_total'] = formatLang(self.env, amount_total, currency_obj=currency),
    #
    #         tax_totals['price_after_discount'] = order.price_after_discount
    #         order.tax_totals = tax_totals

    def action_cancel(self):
        # Kiểm tra điều kiện trước khi hủy đơn hàng
        for order in self:
            # Kiểm tra hợp đồng đã ký kết
            linked_contracts = self.env['signed.contract'].search([('order_id', '=', order.id)])
            invalid_contracts = linked_contracts.filtered(lambda c: c.state not in ['new', 'cancel'])

            if invalid_contracts:
                raise ValidationError(_('Không thể hủy đơn hàng vì có hợp đồng đã ký kết ở trạng thái khác New hoặc Cancel'))

            # Kiểm tra đề nghị thanh toán
            linked_payments = self.env['recommend.payment'].search([('order_id', '=', order.id)])
            invalid_payments = linked_payments.filtered(lambda p: p.state not in ['new', 'cancel'])

            if invalid_payments:
                raise ValidationError(_('Không thể hủy đơn hàng vì có đề nghị thanh toán ở trạng thái khác New hoặc Cancel'))

        return super(SaleOrder, self).action_cancel()

    def _cron_update_custom_discount_sale(self):
        for res in self.search([]):
            res.order_line._compute_amount()
            res._compute_amounts()

    @api.depends('team_leader_id')
    def _compute_crm_area(self):
        for res in self:
            domain = []
            if res.team_leader_id:
                domain = [('leader_ids', 'in', res.team_leader_id.ids)]

            res.compute_crm_area = json.dumps(domain)

    @api.depends('signed_contract_ids')
    def compute_signed_contract_state(self):
        for res in self:
            processing = res.signed_contract_ids.filtered(lambda x: x.state == 'processing')
            res.is_signed_contract_state = processing and True or False

    # def _compute_sampling_record_count(self):
    #     for res in self:
    #         search_samp_rec = self.env['sampling.record'].search([('order_id', '=', res.id)])
    #         res.sampling_record_count = len(search_samp_rec)

    def _compute_contract_count(self):
        for res in self:
            search_contract = self.env['signed.contract'].search([('order_id', '=', res.id)])
            res.contract_count = len(search_contract)

    @api.onchange('team_id')
    def _onchange_team_id(self):
        if self.team_id and self.team_id.user_id:
            area_ids = self.env['crm.area'].search([
                ('leader_ids', 'in', self.team_id.user_id.ids)
            ])
            if not self.crm_area_id and area_ids:
                self.crm_area_id = area_ids[0]
            elif area_ids and self.crm_area_id and self.crm_area_id not in area_ids:
                self.crm_area_id = area_ids[0]

    def get_account_move_id(self):
        if self.invoice_ids:
            return self.invoice_ids[0].id
        return False

    def action_recommend_payment(self):
        result = {
            "type": "ir.actions.act_window",
            "res_model": "recommend.payment",
            "name": _("Recommend payment"),
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_active_model': 'sale.order',
                'default_signed_contract_id': self.get_signed_contract(self.id).id if self.get_signed_contract(self.id) else '',
                'default_order_id': self.id,
                'default_sale_id': self.id,
            }
        }
        return result

    def action_view_recommend_payment(self):
        result = {
            "type": "ir.actions.act_window",
            "res_model": "recommend.payment",
            "name": _("Recommend payment"),
            'view_mode': 'tree,form',
            'domain': [('id', 'in', self.recommend_payment_ids.ids)],
            'context': {
                'default_sale_id': self.id,
            }
        }
        return result

    # @api.depends('order_line.price_subtotal', 'order_line.price_tax', 'order_line.price_total', 'price_after_discount', 'customer_discount')
    # def _compute_amounts(self):
    #     """Compute the total amounts of the SO."""
    #     for order in self:
    #         order_lines = order.order_line.filtered(lambda x: not x.display_type)
    #         order.amount_untaxed = sum(order_lines.mapped('price_subtotal'))
    #         order.price_after_discount = order.amount_untaxed - order.customer_discount
    #         order.amount_tax_after_discount = order.amount_untaxed * order.customer_discount / 100
    #         tax = order_lines.mapped('tax_id')
    #         amount_tax = 0
    #         for tx in tax:
    #             total_line = sum(order_lines.filtered(lambda x: tx._origin.id in x.tax_id.ids).mapped('price_subtotal'))
    #             try:
    #                 amount_tax += ((total_line - (order.customer_discount / order.amount_untaxed * total_line)) * tx.amount) / 100
    #             except ZeroDivisionError:
    #                 amount_tax += 0
    #         order.amount_tax = amount_tax
    #         order.amount_total = amount_tax + order.price_after_discount

    @api.onchange('sale_order_template_id')
    def _onchange_sale_order_template_id(self):
        super(SaleOrder, self)._onchange_sale_order_template_id()
        if self.sale_order_template_id:
            self.have_frequency = self.sale_order_template_id.have_frequency

    def create_contract(self):
        contract_form_id = self.sale_order_template_id.contract_form_id
        context = {
            'default_form_contract_id': contract_form_id and contract_form_id.id or False,
            'default_order_id': self.id,
            'default_partner_id': self.partner_id and self.partner_id.id or False,
            'default_sampling_location': self.partner_id and self.partner_id.street or False,
            'default_fax_partner': self.partner_id and self.partner_id.phone or False,
            'default_date_contract': self and self.date_order or False,
            'create_order_line': True,
            'default_contract_type_id': contract_form_id and contract_form_id.contract_type_id.id or False,
            'default_product_of_contract': contract_form_id.product_of_contract,
            'default_contract_quality': contract_form_id.contract_quality,
            'default_formatlity_contract': contract_form_id.formality_contract,
        }
        # self.message_post(body='Hợp đồng đã tạo')
        result = {
            "type": "ir.actions.act_window",
            "res_model": "signed.contract",
            "name": _("Signed Contract"),
            'view_mode': 'form',
            'context': context,
            'target': 'new'
        }
        return result

    def action_view_contract(self):
        search_contract = self.env['signed.contract'].search([('order_id', '=', self.id)])

        result = {
            "type": "ir.actions.act_window",
            "res_model": "signed.contract",
            "domain": [('id', 'in', search_contract.ids)],
            "name": "Signed Contract",
            'view_mode': 'tree,form',
        }
        return result

    def action_view_sampling_record(self):
        search_samp_rec = self.env['sampling.record'].search([('order_id', '=', self.id)])

        result = {
            "type": "ir.actions.act_window",
            "res_model": "sampling.record",
            "domain": [('id', 'in', search_samp_rec.ids)],
            "name": "Sampling Record",
            'view_mode': 'tree,form',
        }
        return result

    def create_sampling_record(self):
        return {
            "type": "ir.actions.act_window",
            "res_model": "wizard.create.sample",
            "name": "Sampling Record",
            'view_mode': 'form',
            'context': {
                'default_sale_id': self.id,
            },
            'target': 'new',
        }

    def action_quotation_send(self):
        action = super(SaleOrder, self).action_quotation_send()

        if 'context' in action:
            action['context']['is_sale_order'] = True
        return action

    def _cron_update_sequence(self):
        seq_id = self.env.ref('biz_client_hsevn.seq_sale_order')
        max_number_next_actual = 0
        number_next_actual = 0

        for sale in self.search([]):
            prefix = sale.name.split('/')[0]

            match = re.search(r'\d+', prefix)
            if match:
                number_next_actual = int(match.group())

            if number_next_actual > max_number_next_actual:
                max_number_next_actual = number_next_actual

            seq_id.write({
                'number_next_actual': number_next_actual
            })
            seq_date = fields.Datetime.context_timestamp(
                self, fields.Datetime.to_datetime(sale.date_order) or fields.Datetime.now())
            name = self.env['ir.sequence'].next_by_code('sale.order', sequence_date=seq_date)
            sale.name = name

        seq_id.number_next_actual = max_number_next_actual + 1

    def _prepare_invoice(self):
        self.ensure_one()
        res = super(SaleOrder, self)._prepare_invoice()
        res.update({
            'crm_area_id': self.crm_area_id.id
        })
        return res

    def print_report_atmt(self):
        return self.env.ref('biz_client_hsevn.report_bg_mau_atmt').report_action(self)

    def print_report_mtld(self):
        return self.env.ref('biz_client_hsevn.report_bg_mau_mtld').report_action(self)

    def _compute_qr_code_for_pdf(self):
        """
            Generate QR code for PDF report.
            Output: web.base.url + access_url + '?access_token=' + access_token (QR-CODE)
        """
        url = self.build_qr_url()
        qr = self.generate_qr_code_for_pdf(url)
        for rec in self:
            rec.order_qr_code = qr

    def generate_qr_code_for_pdf(self, url):
        # Generate QR code with url
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=2,
            border=0,
        )
        qr.add_data(url)
        qr.make(fit=True)

        img = qr.make_image(fill='black', back_color='white')

        buffered = BytesIO()
        img.save(buffered, format="PNG")
        img_str = base64.b64encode(buffered.getvalue()).decode('utf-8')
        return img_str

    def build_qr_url(self):
        base_url = self.env['ir.config_parameter'].sudo().get_param('web.base.url')
        url = base_url + self.access_url
        if self.access_token:
            url += '?access_token=' + self.access_token
        return url

    def _convert_nn(self, val):
        if val > 0 and val <= 9:
            return '' + to_19[val]
        if (val > 9 and val < 20) or val == 0:
            return to_19[val]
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

    def vietnam_number(self, val):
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

    def _convert_nnn(self, val):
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
                number_format = "{:,.0f}".format(number).replace(',', '.')
            else:
                number_format = "{:,.2f}".format(number)
                list = number_format.split('.')
                number_format = '%s,%s' % (list[0].replace(',', '.'), list[1])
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
        lines = []  # Danh sách duy trì thứ tự gốc
        current_section = None  # Biến lưu section hiện tại

        for line in doc.order_line:
            if line.display_type == 'line_section':
                # Khi gặp line_section, thêm nó vào danh sách trước
                current_section = {
                    'name': line.name,
                    'lines': [],
                    'total': 0,
                    'is_section': True  # Đánh dấu đây là section
                }
                lines.append(current_section)
            else:
                # Nếu không phải line_section, thêm vào nhóm hiện tại
                if current_section:
                    current_section['lines'].append(line)
                    if line.display_type != 'line_note' and line.price_subtotal >= 0:
                        current_section['total'] += line.price_subtotal or 0
                else:
                    # Nếu chưa có section, thêm trực tiếp
                    lines.append({
                        'name': line.name,
                        'lines': [line],
                        'total': line.price_subtotal or 0,
                        'is_section': False
                    })

        return lines

    # def get_lines(self, doc):
    #     """Group order lines by sections and calculate their totals.
    #
    #     Args:
    #         doc (recordset): The sale order document containing order lines.
    #
    #     Returns:
    #         dict: A dictionary where keys are unique section IDs and values
    #               contain the section name, list of lines, and total price.
    #     """
    #     if not doc or not doc.order_line:
    #         return {}
    #
    #     lines = {}
    #     section_key = None  # Key duy nhất cho mỗi section
    #     section_name = '/'  # Tên hiển thị cho khách hàng
    #
    #     for line in doc.order_line.filtered(lambda x: x.display_type != 'line_note'):
    #         if line.display_type == 'line_section':
    #             section_key = id(line)  # Dùng ID làm khóa để tránh trùng
    #             section_name = line.name  # Hiển thị đúng tên khách hàng mong muốn
    #             lines[section_key] = {'name': section_name, 'lines': [], 'total': 0}
    #
    #         if section_key is None:
    #             section_key = 'DEFAULT'
    #
    #         if section_key not in lines:
    #             lines[section_key] = {'name': section_name, 'lines': [], 'total': 0}
    #
    #         lines[section_key]['lines'].append(line)
    #         lines[section_key]['total'] += line.price_subtotal or 0
    #
    #     print("========82487343402934", list(lines.values()), lines)
    #     return list(lines.values())  # Trả về danh sách thay vì dict để tránh hiển thị khóa ID

    def intToRoman(self, num):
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

        discount_ratio = 0
        if order.customer_discount and order.amount_untaxed:
            discount_ratio = order.customer_discount / order.amount_untaxed

        tax_base_lines = []
        for line in order_lines:
            base_line = line._convert_to_tax_base_line_dict()
            if discount_ratio:
                # Giảm theo tỉ lệ lên price_subtotal
                base_line['price_subtotal'] *= (1 - discount_ratio)
            tax_base_lines.append(base_line)

        tax_totals = self.env['account.tax']._prepare_tax_totals(tax_base_lines, currency)
        return list(tax_totals.get('groups_by_subtotal', {}).values())[0] if tax_totals.get('groups_by_subtotal') else []

    def get_total(self, order):
        currency = order.currency_id or order.company_id.currency_id
        order_lines = order.order_line.filtered(lambda x: not x.display_type)

        discount_ratio = 0
        if order.customer_discount and order.amount_untaxed:
            discount_ratio = order.customer_discount / order.amount_untaxed

        tax_base_lines = []
        for line in order_lines:
            base_line = line._convert_to_tax_base_line_dict()
            if discount_ratio:
                base_line['price_subtotal'] *= (1 - discount_ratio)
            tax_base_lines.append(base_line)

        tax_totals = self.env['account.tax']._prepare_tax_totals(tax_base_lines, currency)
        return tax_totals.get('amount_total', order.amount_total)

    @api.onchange('have_frequency')
    def _onchange_have_frequency(self):
        try:
            # Get the parameter value safely, with proper error handling
            param_value = self.env['ir.config_parameter'].sudo().get_param('sgc_app.number_frequency_order', '0')
            # Convert to float safely
            frequency_value = float(param_value) if param_value else 0.0

            # Apply the frequency value to each order line
            if self.order_line:
                for line in self.order_line:
                    line.frequency = frequency_value if self.have_frequency else 1.0
        except (ValueError, Exception) as e:
            _logger.error(f"Error updating frequency: {e}")
            # Display a user-friendly message
            return {
                'warning': {
                    'title': _('Warning'),
                    'message': _('Could not update frequency values. Please check the configuration.')
                }
            }

    def _cron_update_customer_discount(self, id):
        domain = []
        if id:
            domain = [('id', '=', int(id))]
        orders = self.env['sale.order'].search(domain)
        for order in orders:
            amount_before_discounts = order.order_line.filtered(lambda x: not x.display_type and x.price_unit > 0)
            customer_discounts = order.order_line.filtered(lambda x: not x.display_type and x.price_unit < 0)
            order.amount_before_discount = sum(amount_before_discounts.mapped('price_subtotal'))
            order.customer_discount = sum(customer_discounts.mapped('price_unit'))


class SaleOrderLine(models.Model):
    _inherit = 'sale.order.line'

    stt = fields.Char("STT")
    is_accept = fields.Boolean(string="Is Accept?", default=False)
    frequency = fields.Float('Frequency', default=lambda self: self._get_default_frequency())
    acceptance_frequency = fields.Float(string='Tần suất nghiệm thu', compute='_compute_acceptance_frequency', store=True)

    @api.depends('order_id.signed_contract_ids', 'order_id.signed_contract_ids.acceptance_minute_ids.state')
    def _compute_acceptance_frequency(self):
        for line in self:
            contracts = line.order_id.signed_contract_ids
            if not contracts:
                line.acceptance_frequency = 0.0
                continue

            details = self.env['co.acceptance.minute.detail'].search([
                ('sale_line_id', '=', line.id),
                ('acceptance_minute_id.signed_contract_id', 'in', contracts.ids),
                ('acceptance_minute_id.state', '=', 'completed'),
            ])
            line.acceptance_frequency = sum(details.mapped('frequency'))

    def _get_default_frequency(self):
        if self.order_id.have_frequency:
            value = self.env['ir.config_parameter'].sudo().get_param('sgc_app.number_frequency_order', '0')
        else:
            value = 1
        return float(value)

    def _convert_to_tax_base_line_dict(self, **kwargs):
        result = super(SaleOrderLine, self)._convert_to_tax_base_line_dict(**kwargs)
        if self.order_id and self.order_id.have_frequency:
            result.update({
                'frequency': self.frequency
            })

        result['customer_discount'] = self.order_id.customer_discount
        return result

    @api.depends('order_id.have_frequency', 'order_id.customer_discount', 'frequency', 'product_uom_qty', 'discount', 'price_unit', 'tax_ids')
    def _compute_amount(self):
        return super(SaleOrderLine, self)._compute_amount()

    def _prepare_invoice_line(self, **optional_values):
        values = super(SaleOrderLine, self)._prepare_invoice_line(**optional_values)
        if not values.get('frequency') and self.order_id.have_frequency:
            values.update({
                'frequency': self.frequency
            })
        return values
