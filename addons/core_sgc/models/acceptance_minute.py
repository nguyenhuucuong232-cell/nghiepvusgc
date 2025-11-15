# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.

import json
from datetime import datetime

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class AcceptanceMinute(models.Model):
    _name = 'acceptance.minute'
    _inherit = ['portal.mixin', 'mail.thread', 'mail.activity.mixin']
    _description = 'Acceptance minute'

    def _default_number_minutes(self):
        return self.env['ir.sequence'].next_by_code('acceptance.minute')

    active = fields.Boolean(default=True)
    title = fields.Char("Title")
    partner_id = fields.Many2one('res.partner', 'Partner', required=True)
    partner_ids = fields.Many2many('res.partner', string='Partners', compute="_compute_partner_domain")
    a_headquarter = fields.Char('Headquarter', related="partner_id.street")
    a_phone = fields.Char('Phone', related="partner_id.phone")
    a_vat = fields.Char('VAT', related="partner_id.vat")
    a_fax = fields.Char('Fax', related="partner_id.fax")
    a_represent_id = fields.Many2one('res.partner', 'Represent', related="partner_id", store=True)
    a_function = fields.Char('Function', related="a_represent_id.function")

    name = fields.Char('Number minutes', default=_default_number_minutes)
    signed_contract_id = fields.Many2one('signed.contract', 'Number Contract', domain="[('state','not in',['new','canceled'])]")
    acceptance_minute_id = fields.Many2one('acceptance.minute')
    domain_order_by_partner = fields.Char(compute='compute_domain_order_by_partner')
    contract_signing_date = fields.Datetime('Contract Signing Date', readonly=False, compute='compute_contract_signing_date', store=True)
    date_create = fields.Datetime('Date of acceptance', default=lambda self: fields.Datetime.now())
    handover_minutes_id = fields.Many2one('handover.document.minutes', 'Handover minutes')
    date_handover_minute = fields.Datetime('Date handover', readonly=False)
    company_id = fields.Many2one('res.company', 'Company', default=lambda self: self.env.company.id, required=True)
    b_headquarter = fields.Char('Headquarter', related="company_id.street")
    b_phone = fields.Char('Phone', related="company_id.phone")
    b_vat = fields.Char('VAT', related="company_id.vat")
    b_fax = fields.Char('Fax', related="company_id.fax")
    b_represent_id = fields.Many2one('hr.employee', 'Represent', related="company_id.represent_id")
    b_function = fields.Char('Function', related="b_represent_id.job_id.name")

    partner_bank_id = fields.Many2one('res.partner.bank', 'Account number')
    partner_bank_branch = fields.Char('In')
    content = fields.Html('Content acceptance minutes')
    state = fields.Selection([
        ('new', 'Newly created'),
        ('completed', 'Handover completed'),
        ('cancel', 'Cancel')
    ], string="State", default='new')

    conduct_acceptance = fields.Text("Conduct acceptance test")
    according_to_power_of_attorney_no = fields.Char('According to power of attorney No',
                                                    default='01-CNSG/UQ/2023 ngày 03 tháng 01 năm 2023', required=True)
    according_to_power_of_attorney_no_a = fields.Char('According to power of attorney No', required=False)
    show_power_attorney_no = fields.Boolean('Show power of attornay no?', default=False, copy=False)
    show_power_attorney_no_a = fields.Boolean('Show power of attornay no?', default=False, copy=False)
    partner_id_customer_code = fields.Char('Customer Code', related="partner_id.customer_code")
    a_represent_id_customer_code = fields.Char('Represent Code', related="a_represent_id.customer_code")

    acceptance_minute_detail_ids = fields.One2many('co.acceptance.minute.detail', 'acceptance_minute_id', 'Details')

    has_attachment = fields.Boolean('Has attachment')

    @api.depends('partner_id')
    def _compute_partner_domain(self):
        for res in self:
            array = []
            res.partner_ids = False
            if res.partner_id:
                array.append(res.partner_id.id)
                search_partner = self.env['res.partner'].search([('parent_id', '=', res.partner_id.id)])
                for se in search_partner:
                    array.append(se.id)
            if array:
                res.partner_ids = [(6, 0, array)]

    def action_cancel(self):
        self.write({
            'state': 'cancel'
        })

    @api.depends('partner_id')
    def compute_domain_order_by_partner(self):
        for res in self:
            domain = []
            if res.partner_id:
                domain = [('partner_id', '=', res.partner_id.id)]

            res.domain_order_by_partner = json.dumps(domain)

    @api.onchange('handover_minutes_id')
    def onechange_date_handover_minute(self):
        self.ensure_one()
        if self.handover_minutes_id:
            self.date_handover_minute = self.handover_minutes_id.date_handover

    def compute_date_handover_minute(self):
        for rec in self:
            if rec.handover_minutes_id:
                rec.date_handover_minute = rec.handover_minutes_id.date_handover

    def compute_contract_signing_date(self):
        for rec in self:
            if rec.signed_contract_id:
                rec.contract_signing_date = rec.signed_contract_id.start_date

    @api.onchange('signed_contract_id')
    def onchange_signed_contract_id(self):
        self.ensure_one()
        if self.signed_contract_id:
            self.partner_id = self.signed_contract_id.partner_id and self.signed_contract_id.partner_id.id or False
            self.contract_signing_date = self.signed_contract_id.start_date

    @api.onchange('partner_id')
    def onchange_partner_id(self):
        for rec in self:
            if rec.partner_id:
                rec.write({
                    'a_headquarter': rec.partner_id.street,
                    'a_phone': rec.partner_id.phone,
                    'a_vat': rec.partner_id.vat,
                    'a_fax': rec.partner_id.fax,
                })
                rec.a_represent_id = rec.partner_id
            else:
                rec.a_represent_id = False

    @api.onchange('a_represent_id')
    def onchange_a_represent_id(self):
        self.ensure_one()
        if self.a_represent_id:
            self.write({
                'a_function': self.a_represent_id.function,
            })

    @api.onchange('company_id')
    def onchange_company_id(self):
        self.ensure_one()
        if self.company_id:
            self.write({
                'b_headquarter': self.company_id.street,
                'b_phone': self.company_id.phone,
                'b_vat': self.company_id.vat,
                'b_fax': self.company_id.fax,
                'b_represent_id': self.company_id.represent_id.id or False
            })
            self.onchange_b_represent_id()

    @api.onchange('b_represent_id')
    def onchange_b_represent_id(self):
        self.ensure_one()
        if self.b_represent_id:
            self.b_function = self.b_represent_id.job_id.name

    @api.onchange('partner_bank_id')
    def onchange_partner_bank_id(self):
        self.ensure_one()
        if self.partner_bank_id:
            name = self.partner_bank_id.bank_id and self.partner_bank_id.bank_id.display_name or False
            if self.partner_bank_id.branch:
                name = name and '%s - %s' % (name, self.partner_bank_id.branch) or self.partner_bank_id.branch
            self.partner_bank_branch = name

    def action_acceptance(self):
        if not self.signed_contract_id:
            raise ValidationError(_("Please select Number Contract to acceptance"))
        frequency = self.signed_contract_id.order_line.mapped('frequency')
        acceptance_frequency = self.signed_contract_id.order_line.mapped('acceptance_frequency')

        if self.signed_contract_id and frequency == acceptance_frequency:
            self.signed_contract_id.write({
                'state': 'acceptance'
            })

        self.write({
            'state': 'completed'
        })
        self.acceptance_minute_detail_ids._compute_frequency_remain()


class AcceptanceMinuteDetail(models.Model):
    _name = 'co.acceptance.minute.detail'
    _description = 'Chi tiết công việc nghiệm thu'

    stt = fields.Integer(string='STT', compute="_compute_stt_number", store=True)
    display_type = fields.Selection([
        ('line_section', "Section"),
        ('line_note', "Note")
    ], default=False, help="Technical field for UX purpose.")
    product_id = fields.Many2one('product.product', string='Sản phẩm')
    service_id = fields.Many2one('co.service', string='Dịch vụ')
    name = fields.Text(string='Diễn giải', compute="_compute_name")
    product_uom_qty = fields.Float(string='Số lượng', default=1.0)
    frequency = fields.Float(string='Tần suất')
    product_uom_id = fields.Many2one('uom.uom', string='Đơn vị tính')
    note = fields.Text(string='Ghi chú')
    acceptance_minute_id = fields.Many2one('acceptance.minute', string="Acceptance Minute", ondelete='cascade')

    sale_line_id = fields.Many2one('sale.order.line', string="Dòng đơn hàng")
    frequency_remain = fields.Float(string='Tần suất còn lại', compute='_compute_frequency_remain', store=True, readonly=True)

    # Thêm field đơn giá và thành tiền theo BA
    price_unit = fields.Float(string='Đơn giá', digits='Product Price',
                             help="Kiểm tra từng dòng của co.acceptance.minute.detail.\n"
                                  "nếu record.acceptance_minute_id.signed_contract_id được thiết thập.\n"
                                  "Thì price_unit lấy theo quy tắc:\n\n"
                                  "sale_order_line = self.env['sale.order.line'].search([\n"
                                  "('signed_contract_id', '=', record.acceptance_minute_id.signed_contract_id.id), "
                                  "('product_id', '=', record.product_id.id) ], limit=1)\n\n"
                                  "record.price_unit = sale_order_line.price_unit\n\n"
                                  "nếu record.acceptance_minute_id.signed_contract_id Không được thiết lập:\n"
                                  "record.price_unit = record.product_id.list_price")

    price_subtotal = fields.Float(string='Thành tiền', compute='_compute_price_subtotal',
                                 store=True, digits='Product Price',
                                 help="tính theo công thức: price_subtotal = product_uom_qty * price_unit")
    tax_id = fields.Many2many('account.tax', string='Thuế', domain=['|', ('active', '=', False), ('active', '=', True)])
    price_tax = fields.Float(string='Tiền thuế', compute='_compute_price_tax', store=True, digits='Product Price',
                            help="Tính theo công thức: price_tax = price_subtotal * thuế")

    @api.depends('price_subtotal', 'tax_id')
    def _compute_price_tax(self):
        for record in self:
            tax_amount = 0.0
            if record.tax_id:
                total_tax_percentage = sum(tax.amount for tax in record.tax_id)
                tax_amount = record.price_subtotal * (total_tax_percentage / 100.0)
            record.price_tax = tax_amount

    @api.depends('product_uom_qty', 'price_unit')
    def _compute_price_subtotal(self):
        """Tính thành tiền = số lượng × đơn giá"""
        for record in self:
            record.price_subtotal = record.product_uom_qty * record.price_unit

    @api.onchange('product_id')
    def _onchange_product_id(self):
        """Khi thay đổi sản phẩm, cập nhật đơn giá tự động"""
        if self.product_id:
            self._update_price_unit()

    @api.depends('acceptance_minute_id.signed_contract_id')
    def _depends_signed_contract(self):
        """Khi thay đổi hợp đồng, cập nhật đơn giá"""
        if self.product_id:
            self._update_price_unit()

    def _update_price_unit(self):
        """Cập nhật đơn giá theo logic BA"""
        if not self.product_id:
            return

        contract = self.acceptance_minute_id.signed_contract_id
        if contract:
            sale_order_line = self.env['sale.order.line'].search(
                [
                    ('order_id.signed_contract_ids', 'in', contract.ids),
                    ('product_id', '=', self.product_id.id)
                ],
                limit=1,
                order="id desc",  # lấy dòng mới nhất
            )
            self.price_unit = sale_order_line.price_unit if sale_order_line else self.product_id.list_price
        else:
            self.price_unit = self.product_id.list_price

    @api.model
    def create(self, vals):
        """Override create để tự động cập nhật đơn giá khi tạo mới"""
        record = super(AcceptanceMinuteDetail, self).create(vals)
        record._update_price_unit()
        return record

    def write(self, vals):
        """Override write để cập nhật đơn giá khi cần thiết"""
        result = super(AcceptanceMinuteDetail, self).write(vals)
        if 'product_id' in vals or 'acceptance_minute_id' in vals:
            for record in self:
                record._update_price_unit()
        return result

    def _compute_frequency_remain(self):
        for rec in self:
            if rec.acceptance_minute_id.state == 'completed':
                frequency_remain = 0
                contract = rec.acceptance_minute_id.signed_contract_id
                sale_line = rec.sale_line_id

                if contract and sale_line:
                    # Lấy tổng frequency của detail hiện tại
                    current_frequency = sale_line.frequency if contract.have_frequency else 1
                    # Lấy tổng acceptance_frequency đã nghiệm thu từ sale_line
                    accepted_frequency = sale_line.acceptance_frequency or 0.0
                    frequency_remain = current_frequency - accepted_frequency

                rec.frequency_remain = frequency_remain

    @api.depends('acceptance_minute_id', 'display_type')
    def _compute_stt_number(self):
        # Lấy tất cả ID liên quan
        all_minutes = self.mapped('acceptance_minute_id')
        for minute in all_minutes:
            # Lấy tất cả dòng thực tế trong từng Acceptance Minute
            records = self.env['co.acceptance.minute.detail'].search([
                ('acceptance_minute_id', '=', minute.id),
                ('display_type', '=', False)
            ], order='id')  # sắp theo id hoặc order theo field khác nếu muốn

            for idx, rec in enumerate(records, start=1):
                rec.stt = idx

        # Nếu là dòng note/section thì stt = 0
        for rec in self:
            if rec.display_type:
                rec.stt = 0

    @api.depends('product_id')
    def _compute_name(self):
        for acc in self:
            # Compute the name field based on the product_id field
            acc.name = acc.product_id.name if acc.product_id else ''
