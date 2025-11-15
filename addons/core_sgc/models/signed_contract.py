# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo import api, fields, models, _
from odoo.tools import float_round, groupby
from datetime import datetime, timedelta, date
from odoo.exceptions import UserError, ValidationError
import logging

_logger = logging.getLogger(__name__)


class SignedContract(models.Model):
    _name = 'signed.contract'
    _inherit = ['portal.mixin', 'mail.thread', 'mail.activity.mixin']
    _rec_name = 'number_contract'
    _description = 'SC'

    def copy(self, default=None):
        self.ensure_one()
        default = dict(default or {})
        if 'number_contract' not in default:
            default['number_contract'] = self.get_sequence()
        return super(SignedContract, self).copy(default=default)

    def _default_number_contract(self):
        return self.get_sequence()

    def _default_giay_uy_quyen(self):

        active_giay_uy_quyen = self.env['giay.uy.quyen'].search([('active_status', '=', True)], limit=1)
        if active_giay_uy_quyen:
            return active_giay_uy_quyen.name
        else:
            return False

    active = fields.Boolean(default=True)
    id_contract = fields.Char('ID Contract', readonly=True)
    number_contract = fields.Char('Number Contract', default=_default_number_contract)
    internal_contract_code = fields.Char(
        string='Mã hợp đồng nội bộ',
        required=True,
        readonly=True,
        default='Sinh khi xác nhận',
        copy=False,
        help="Mã nội bộ tự động, định dạng HD-YYYY-MM-XXX"
    )
    date_contract = fields.Datetime('Date Contract', required=True,
                                    help='Contract creation date (draft created, not signed, not implemented)')
    form_contract_id = fields.Many2one('contract.form', 'Contract Form', required=True)
    have_frequency = fields.Boolean('Frequency', related="order_id.have_frequency")
    state = fields.Selection([
        ('new', 'New'),
        ('processing', 'Processing'),
        ('handover', 'Handover'),
        ('partial_acceptance', 'Partial Acceptance'),
        ('acceptance', 'Acceptance'),
        ('completion', 'Completion'),
        ('canceled', 'Canceled'),
    ], string='State', default="new", tracking=True)
    # content_contract = fields.Char('Content Contract', required=False)
    content_contract = fields.Text('Content Contract', required=False)
    product_of_contract = fields.Text('Product of Contract', required=True)
    contract_quality = fields.Text('Contact Quality', required=True)
    start_date = fields.Datetime('Start date', readonly=False)
    end_date = fields.Datetime('End date', compute='_compute_end_date', store=True)
    formatlity_contract = fields.Text('Formatlity Contract', required=True)
    partner_id = fields.Many2one('res.partner', 'Partner')
    customer_code = fields.Char('Customer Code', related="partner_id.customer_code")
    partner_not_order_id = fields.Many2one('res.partner', 'Partner',
                                           domain="['|',('is_company','=',True),('parent_id','=',False)]")

    order_id = fields.Many2one('sale.order', 'Order Reference', required=True)

    order_ids = fields.Many2many('sale.order', string='Order References')
    partner_ids = fields.Many2many('res.partner', string='Partners',
                                   domain="['|',('is_company','=',True),('parent_id','=',False)]")

    # BÊN A
    fax_partner = fields.Char('Contact number', required=True)
    # fax_company = fields.Char('Fax')
    represent_partner_id = fields.Many2one('res.partner', string='Represent', required=True)
    bank_id = fields.Many2one('res.partner.bank', string='Payment Account')
    account = fields.Text(string='Account')

    # BÊN B
    company_id = fields.Many2one('res.company', default=lambda self: self.env.user.company_id, required=False)
    company_partner_id = fields.Many2one("res.partner", related="company_id.partner_id")
    represent_employee_id = fields.Many2one(related="company_id.represent_id", readonly=False, required=True,
                                            domain="[('department_id', '=', 2)]")
    bank_ids = fields.Many2many('res.partner.bank', string='Payment Account', required=True)

    # account_id = fields.Many2one('account.journal',string='Payment Account')
    condition = fields.Text('Condition', required=True)
    payment_term_id = fields.Many2one(
        related='order_id.payment_term_id',
        readonly=False,
        string='Điều khoản thanh toán')

    @api.onchange('payment_term_id')
    def _onchange_payment_term_id(self):
        if self.payment_term_id:
            self.condition = self.payment_term_id.name
        else:
            self.condition = ''

    method_payments = fields.Text('Payments Method')
    # branch = fields.Text('Branch',default='Tân Hương, Quận Tân Phú, TP.HCM')
    # according_to_power_of_attorney_no = fields.Char('According to power of attorney No',default=_default_giay_uy_quyen, required=True)
    according_to_power_of_attorney_no = fields.Text('According to power of attorney No', default=_default_giay_uy_quyen,
                                                    required=True)
    # according_to_power_of_attorney_no_a = fields.Char('According to power of attorney No', required=False)
    # Tạo field mới according_to_power_of_attorney_no_a chuyển kiểu dữ liệu
    according_to_power_of_attorney_no_1 = fields.Many2one('giay.uy.quyen', string='Theo giấy ủy quyền số',
                                                          domain=[('active_status', '=', True)])
    according_to_power_of_attorney_no_a = fields.Text('According to power of attorney No', required=False)
    plus_money = fields.Float('Plus money')
    tax = fields.Float('Tax VAT')
    total_payment = fields.Monetary('Total Payment', compute='_compute_total_payment')

    signed_contract_line_ids = fields.One2many('signed.contract.line', 'signed_contract_id', string='Detail Contract')
    currency_id = fields.Many2one('res.currency', string='Account Currency',
                                  help="Forces all journal items in this account to have a specific currency (i.e. bank journals). If no currency is set, entries can use any currency.")

    show_power_attorney_no = fields.Boolean('Show power of attornay no?', default=False, copy=False)
    show_power_attorney_no_a = fields.Boolean('Show power of attornay no?', default=False, copy=False)
    show_signer = fields.Boolean('Show signer?', default=False, copy=False)
    sampling_location = fields.Text('Sampling location', required=True, copy=True)
    sampling_time_taken = fields.Text('Sampling time taken', required=True)
    contract_execution_time = fields.Integer('Contract execution time', required=True)
    contract_execution_option = fields.Selection([
        ('day', _('day')),
        ('month', _('month')),
        ('year', _('year'))
    ], default='day', string='Date Options')

    time_allowed_payment = fields.Integer(string="Thời gian cho phép thanh toán")
    allowed_payment_option = fields.Selection([
        ('day', _('day')),
        ('month', _('month')),
        ('year', _('year'))
    ], default='day', string='Date Options')

    contract_type_id = fields.Many2one(related='form_contract_id.contract_type_id')

    user_id = fields.Many2one(
        string="Responsible Employee",
        related='order_id.user_id',
        store=True, readonly=False, index=True,
        domain=lambda
            self: "[('groups_id', '=', {}), ('share', '=', False), ('company_ids', '=', company_id), ('employee_id.department_id.id', '=', 31)]".format(
            self.env.ref("sales_team.group_sale_salesman").id
        ))

    handover_minutes_ids = fields.One2many("handover.document.minutes", 'signed_contract_id')
    handover_document_count = fields.Integer(compute='compute_handover_document_count')

    acceptance_minute_ids = fields.One2many('acceptance.minute', 'signed_contract_id')
    acceptance_minute_count = fields.Integer(compute='compute_acceptance_minute_count')

    recommend_payment_ids = fields.One2many('recommend.payment', 'signed_contract_id', 'Recommend payment')
    recommend_payment_count = fields.Integer(compute='compute_recommend_payment_count')
    sampling_record_count = fields.Integer('Sampling Record Count', compute="_compute_sampling_record_count")

    order_line = fields.Many2many('sale.order.line', compute="compute_order_line")
    tax_totals = fields.Binary(related='order_id.tax_totals')
    customer_discount = fields.Float(related='order_id.customer_discount', string="Customer discount (%)")
    amount_before_discount = fields.Float('Amount before discount', related='order_id.amount_before_discount')
    # price_after_discount = fields.Float(related='order_id.price_after_discount', string="Remaining price after discount")
    amount_tax = fields.Monetary(related='order_id.amount_tax')
    amount_untaxed = fields.Monetary(related='order_id.amount_untaxed')
    amount_total = fields.Monetary(related='order_id.amount_total', store=True)
    project_ids = fields.One2many('project.project', 'signed_contract_id', string='Project')

    payment_method_id = fields.Many2one('co.payment.method', string='Payment Method', required=True)
    line_height = fields.Selection(string='Line Height', selection=[
        ('1', '1'),
        ('1.1', '1.1'),
        ('1.2', '1.2'),
        ('1.3', '1.3'),
        ('1.4', '1.4'),
        ('1.5', '1.5'),
        ('1.6', '1.6'),
        ('1.7', '1.7'),
        ('1.8', '1.8'),
        ('1.9', '1.9'),
        ('2', '2')], default='1.5')

    is_overdue = fields.Boolean(string='Quá hạn', compute='_compute_is_overdue', store=True)
    overdue_reason_id = fields.Many2one('co.contract.overdue.reason', string='Overdue Reason')
    detail_reason = fields.Text(string='Detail Reason')

    show_action_create_ams = fields.Boolean(compute="compute_show_action_create_ams", default=False)

    @api.depends('order_line.frequency', 'order_line.acceptance_frequency')
    def compute_show_action_create_ams(self):
        for sc in self:
            lines = sc.order_line.filtered(lambda l: not l.display_type)
            acceptance_frequency = sum(lines.mapped('acceptance_frequency') or [0])
            frequency = sum(lines.mapped('frequency') or [0])
            sc.show_action_create_ams = acceptance_frequency < frequency

    @api.depends('end_date')
    def _compute_is_overdue(self):
        today = fields.Date.today()
        for contract in self:
            # Kiểm tra xem end_date có phải là datetime hay không
            if contract.end_date:
                if isinstance(contract.end_date, datetime):
                    # Chuyển datetime thành date để so sánh
                    contract_end_date = contract.end_date.date()
                else:
                    contract_end_date = contract.end_date

                # So sánh sau khi đã chuyển đổi đúng kiểu dữ liệu
                contract.is_overdue = bool(contract_end_date < today and contract.state != 'completion')
            else:
                contract.is_overdue = False

    @api.depends(
        'start_date',
        'contract_execution_time',
        'contract_execution_option',
        'time_allowed_payment',
        'allowed_payment_option'
    )
    def _compute_end_date(self):
        for res in self:
            end_date = False
            # Tính ngày kết thúc hợp đồng dựa trên thời gian thực hiện
            if res.start_date and res.contract_execution_time and res.contract_execution_option:
                if res.contract_execution_option == 'day':
                    end_date = res.start_date + timedelta(days=res.contract_execution_time)
                elif res.contract_execution_option == 'month':
                    end_date = res.start_date + timedelta(days=res.contract_execution_time * 30)
                elif res.contract_execution_option == 'year':
                    end_date = res.start_date + timedelta(days=res.contract_execution_time * 365)

            # Nếu có thêm điều kiện thời gian cho phép thanh toán
            if end_date and res.time_allowed_payment and res.allowed_payment_option:
                if res.allowed_payment_option == 'day':
                    end_date = end_date + timedelta(days=res.time_allowed_payment)
                elif res.allowed_payment_option == 'month':
                    end_date = end_date + timedelta(days=res.time_allowed_payment * 30)
                elif res.allowed_payment_option == 'year':
                    end_date = end_date + timedelta(days=res.time_allowed_payment * 365)

            res.end_date = end_date

    def action_create_ams(self):
        self.ensure_one()
        lines = self.order_line.filtered(lambda l: not l.display_type)
        acceptance_frequency = sum(lines.mapped('acceptance_frequency') or [0])
        frequency = sum(lines.mapped('frequency') or [0])

        if self.state in ['completion', 'canceled']:
            raise UserError(_('Cannot create acceptance minutes for contracts in Completion or Canceled state.'))

        if acceptance_frequency >= frequency:
            raise UserWarning(_('All acceptance minutes have been created for this contract.'))

        # sale_order_lines = self.env['sale.order.line'].search([
        #     ('order_id', '=', self.order_id.id),
        #     ('is_accept', '=', True)
        # ])
        #
        # if not sale_order_lines:
        #     raise UserError(_('No accepted sale order lines available for creating acceptance minutes.'))

        # Popup confirmation
        confirmation_message = _('Are you sure you want to perform acceptance?')
        return {
            'name': _('Confirm Acceptance'),
            'type': 'ir.actions.act_window',
            'res_model': 'confirm.acceptance.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_contract_id': self.id,
                'default_message': confirmation_message,
            }
        }

    @api.onchange('form_contract_id')
    def onchange_form_contract_id(self):
        """
        Update fields based on the selected form contract.

        This method is triggered when the form_contract_id field changes. It maps and
        copies specific fields from the selected form contract to the current record.
        If an AttributeError occurs during the process, it logs the error.

        :raises: AttributeError: If a mapped field is not found in the form contract.
        """
        self.ensure_one()
        if not self.form_contract_id:
            return

        field_mapping = {
            'product_of_contract': 'product_of_contract',
            'contract_quality': 'contract_quality',
            'formatlity_contract': 'formality_contract'
        }

        try:
            for self_field, contract_field in field_mapping.items():
                setattr(self, self_field, getattr(self.form_contract_id, contract_field))
        except AttributeError as e:
            # Handle the error, maybe log it or show a user-friendly message
            _logger.error(f"Error updating fields from form contract: {e}")

    @api.depends('order_id')
    def compute_order_line(self):
        for res in self:
            res.order_line = [(6, 0, res.order_id.order_line.ids)]

    @api.depends('recommend_payment_ids')
    def compute_recommend_payment_count(self):
        for res in self:
            res.recommend_payment_count = len(res.recommend_payment_ids)

    @api.depends('handover_minutes_ids')
    def compute_handover_document_count(self):
        for res in self:
            res.handover_document_count = len(res.handover_minutes_ids)

    @api.depends('acceptance_minute_ids')
    def compute_acceptance_minute_count(self):
        for res in self:
            res.acceptance_minute_count = len(res.acceptance_minute_ids)

    def view_acceptance_minute(self):
        return {
            'name': _('Acceptance minutes'),
            'view_mode': 'tree,form',
            'res_model': 'acceptance.minute',
            'type': 'ir.actions.act_window',
            'domain': [('id', 'in', self.acceptance_minute_ids.ids)]
        }

    def view_handover_document(self):
        return {
            'name': _('Handover document minutes'),
            'view_mode': 'tree,form',
            'res_model': 'handover.document.minutes',
            'type': 'ir.actions.act_window',
            'domain': [('id', 'in', self.handover_minutes_ids.ids)]
        }

    def create_handover_document_minutes(self):
        return {
            'name': _('Handover document minutes'),
            'view_mode': 'form',
            'res_model': 'handover.document.minutes',
            'type': 'ir.actions.act_window',
            'target': 'new',
            'context': {
                'default_sale_id': self.order_id.id,
                'default_signed_contract_id': self.id
            }
        }

    def action_view_project(self):
        return {
            'name': _('Project'),
            'view_mode': 'tree,form',
            'res_model': 'project.project',
            'type': 'ir.actions.act_window',
            'domain': [('id', 'in', self.project_ids.ids)]
        }

    def create_project(self):
        return {
            'name': _('Project'),
            'view_mode': 'form',
            'res_model': 'project.project',
            'type': 'ir.actions.act_window',
            'target': 'new',
            'context': {
                'default_signed_contract_id': self.id
            }
        }

    def _compute_sampling_record_count(self):
        for res in self:
            search_samp_rec = self.env['sampling.record'].search([('signed_contract_id', '=', res.id)])
            res.sampling_record_count = len(search_samp_rec)

    def action_view_sampling_record(self):
        search_samp_rec = self.env['sampling.record'].search([('signed_contract_id', '=', self.id)])

        result = {
            "type": "ir.actions.act_window",
            "res_model": "sampling.record",
            "domain": [('id', 'in', search_samp_rec.ids)],
            "name": _("Sampling Record"),
            'view_mode': 'tree,form',
        }
        return result

    def action_sampling_record(self):
        sampling_record_id = self.env['sampling.record'].with_context(create_order_line=True).create({
            'signed_contract_id': self.id,
        })
        result = {
            "type": "ir.actions.act_window",
            "res_model": "sampling.record",
            "res_id": sampling_record_id.id,
            "name": _("Sampling Record"),
            'view_mode': 'form',
        }
        return result

    @api.onchange('partner_not_order_id')
    def change_partner_domain(self):
        for res in self:
            if res.partner_not_order_id:
                res.partner_ids = [(6, 0, [res.partner_not_order_id.id])]
                res.partner_id = res.partner_not_order_id

    def get_sequence(self):
        search_old = self.search([], limit=1, order="id desc")
        date_now = datetime.now().year
        if search_old:
            date_old = search_old.create_date.year
            if date_now > date_old:
                search_sequence = self.env['ir.sequence'].search([('code', '=', 'signed.contract')], limit=1)
                search_sequence.sudo().write({
                    'number_next_actual': 1
                })

        sequence_id = self.env['ir.sequence'].next_by_code('signed.contract')

        return sequence_id

    @api.onchange('order_id')
    def change_content_contract(self):
        for res in self:
            total = 0.0
            domain = ['|', ('is_company', '=', True), ('parent_id', '=', False)]
            if res.order_id:
                order_id = res.order_id
                if res.signed_contract_line_ids.filtered(lambda x: x.check_order_ref == True):
                    res.signed_contract_line_ids.with_context(allow_unlink=True).unlink()
                res.order_id = order_id
                for line in res.order_id.order_line:
                    vals = {
                        'product_id': line.product_template_id.id,
                        'product_qty': line.product_uom_qty,
                        'frequency': line.frequency,
                        'product_uom_id': line.product_uom.id,
                        'price_unit': line.price_unit,
                        'tax_id': line.tax_id,
                        'sequence': line.sequence,
                        'name': line.name,
                        'display_type': line.display_type,
                        'check_order_ref': True,
                    }
                    res.signed_contract_line_ids = [(0, 0, vals)]

                res.content_contract = res.order_id.quote_content
                res.partner_id = res.order_id.partner_id
                res.date_contract = res.order_id.date_order
                domain += [('id', '=', res.order_id.partner_id.id)]
                res.tax = res.order_id.amount_tax
                res.currency_id = res.order_id.currency_id
                total = res.order_id.amount_untaxed
                search_partner = self.env['res.partner'].search(domain)
                res.partner_ids = [(6, 0, search_partner.ids)]
                res.partner_not_order_id = res.order_id.partner_id
            else:
                tax = False
                if res.signed_contract_line_ids:
                    for line in res.signed_contract_line_ids:
                        if line.tax_id:
                            tax = line.tax_id[0]
                            break
                    for line in res.signed_contract_line_ids:
                        total += line.price_subtotal
                res.tax = tax and res.plus_money * tax.amount / 100 or 0
                res.content_contract = False
                res.partner_id = False
                res.date_contract = False
                # res.number_contract = False
                res.currency_id = False
                res.partner_not_order_id = False
            res.plus_money = total

    @api.onchange("partner_id")
    def _onchange_partner_id(self):
        domain = [('state', 'in', ['sale', 'done'])]
        if self.partner_id:
            self.represent_partner_id = self.partner_id
            domain += [('partner_id', '=', self.partner_id.id)]

        order_ids = self.env['sale.order'].search(domain)
        self.order_ids = [(6, 0, order_ids.ids)]

        if not self.partner_id and self.partner_ids:
            self.partner_not_order_id = False
            self.represent_partner_id = False
            if self.order_id:
                return {'domain': {'partner_not_order_id': [('id', 'in', self.partner_ids.ids)]}}

        if self.partner_id:
            self.fax_partner = self.partner_id.phone
            self.sampling_location = self.partner_id.street
            if not self.order_id:
                return {'domain': {'partner_id': ['|', ('is_company', '=', True), ('parent_id', '=', False)]}}

    @api.depends("plus_money", "tax")
    def _compute_total_payment(self):
        # Iterate over each record in the current set of records
        for res in self:
            # Initialize the total payment amount to 0.0
            total = 0.0
            # Check if the 'plus_money' field has a value
            if res.plus_money:
                # Add the value of 'plus_money' to the total payment amount
                total += res.plus_money
            # Check if the 'tax' field has a value
            if res.tax:
                # Add the value of 'tax' to the total payment amount
                total += res.tax
            # Set the computed total payment amount to the 'total_payment' field of the current record
            res.total_payment = total

    def action_notification_start_signed_contract(self):
        """
        Method xử lý khi người dùng nhấn nút "Bắt đầu"
        Theo BA: Trigger sinh mã hợp đồng nội bộ và chuyển trạng thái sang processing
        """
        for contract in self:
            # Kiểm tra nếu field internal_contract_code chưa có
            if not contract.internal_contract_code or contract.internal_contract_code == 'Sinh khi xác nhận':
                # Sinh mã theo định dạng HD-YYYY-MM-XXX
                new_code = contract._generate_internal_contract_code()
                # Gán mã vào field và chuyển trạng thái hợp đồng sang processing
                contract.write({
                    'internal_contract_code': new_code,
                    'state': 'processing',
                    'start_date': datetime.now()
                })
            else:
                # Nếu đã có mã rồi thì chỉ chuyển trạng thái
                contract.write({
                    'state': 'processing',
                    'start_date': datetime.now()
                })

        # Hiển thị confirmation popup như yêu cầu hiện tại
        confirmation_message = _('Are you sure you want to perform acceptance?')
        return {
            'name': _('Start Signed Contract'),
            'type': 'ir.actions.act_window',
            'res_model': 'co.start.signed.contract',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_contract_id': self.id,
                'default_message': confirmation_message,
            }
        }

    def action_start(self):
        """
        Method xử lý logic start hợp đồng
        """
        for contract in self:
            # Kiểm tra nếu field internal_contract_code chưa có
            if not contract.internal_contract_code or contract.internal_contract_code == 'Sinh khi xác nhận':
                # Sinh mã theo định dạng HD-YYYY-MM-XXX
                new_code = contract._generate_internal_contract_code()
                # Gán mã vào field và chuyển trạng thái hợp đồng sang processing
                contract.write({
                    'internal_contract_code': new_code,
                    'state': 'processing',
                    'start_date': datetime.now()
                })
            else:
                # Nếu đã có mã rồi thì chỉ chuyển trạng thái
                contract.write({
                    'state': 'processing',
                    'start_date': datetime.now()
                })

    def _generate_internal_contract_code(self):
        """
        Sinh mã hợp đồng nội bộ theo format HD-YYYY-MM-XXX
        Theo BA: Sử dụng sequence để đảm bảo tính duy nhất và reset mỗi tháng
        """
        # Sử dụng sequence để đảm bảo tính duy nhất
        sequence = self.env['ir.sequence'].next_by_code('signed.contract.internal.code')
        if not sequence:
            raise ValidationError(_('Không thể sinh mã hợp đồng nội bộ. Vui lòng liên hệ quản trị viên.'))

        return sequence

    @api.constrains('internal_contract_code')
    def _check_internal_contract_code_unique(self):
        """
        Kiểm tra tính duy nhất của mã hợp đồng nội bộ
        Theo BA: Mã phải khác nhau giữa các bản ghi
        """
        for record in self:
            if record.internal_contract_code and record.internal_contract_code != 'Sinh khi xác nhận':
                existing = self.search([
                    ('internal_contract_code', '=', record.internal_contract_code),
                    ('id', '!=', record.id)
                ])
                if existing:
                    raise ValidationError(_('Mã hợp đồng nội bộ "%s" đã tồn tại. Vui lòng sử dụng mã khác.') % record.internal_contract_code)

    def action_cancel(self):
        self.write({
            'state': 'canceled',
        })

    @api.model
    def create(self, vals):
        context = self._context

        if 'number_contract' in vals:
            vals['id_contract'] = vals['number_contract']

        res = super(SignedContract, self.sudo()).create(vals)

        if context.get('create_order_line'):
            domain = ['|', ('is_company', '=', True), ('parent_id', '=', False),
                      ('id', '=', res.order_id.partner_id.id)]
            for line in res.order_id.order_line:
                vals = {
                    'product_id': line.product_template_id.id,
                    'product_qty': line.product_uom_qty,
                    'frequency': line.frequency,
                    'product_uom_id': line.product_uom.id,
                    'price_unit': line.price_unit,
                    'tax_id': line.tax_id,
                    'sequence': line.sequence,
                    'name': line.name,
                    'display_type': line.display_type,
                    'check_order_ref': True,
                }
                res.signed_contract_line_ids = [(0, 0, vals)]
            res.content_contract = res.order_id.quote_content
            res.id_contract = res.number_contract
            res.partner_id = res.order_id.partner_id
            res.date_contract = res.order_id.date_order
            res.plus_money = res.order_id.amount_untaxed
            search_partner = self.env['res.partner'].search(domain)
            res.partner_ids = [(6, 0, search_partner.ids)]
            res.tax = res.order_id.amount_tax
            res.currency_id = res.order_id.currency_id
            domain_part = [('state', 'in', ['sale', 'done']), ('partner_id', '=', res.partner_id.id)]
            search_order = self.env['sale.order'].search(domain_part)
            res.order_ids = [(6, 0, search_order.ids)]

        if res.order_id:
            res.order_id.message_post(body='Hợp đồng đã tạo')

        return res

    def write(self, vals):
        if 'order_id' in vals and 'signed_contract_line_ids' in vals:
            del vals['signed_contract_line_ids']
        res = super(SignedContract, self).write(vals)
        if 'start_date' in vals:
            for rex in self:
                search_acceptance_minute = self.env['acceptance.minute'].search([('signed_contract_id', '=', rex.id)])
                for rec in search_acceptance_minute:
                    rec.write({
                        'contract_signing_date': self.start_date
                    })
                search_recommend_payment = self.env['recommend.payment'].search([('signed_contract_id', '=', rex.id)])
                for rec in search_recommend_payment:
                    rec.write({
                        'contract_signing_date': self.start_date
                    })
                search_handover_document_minutes = self.env['handover.document.minutes'].search(
                    [('signed_contract_id', '=', rex.id)])
                for rec in search_handover_document_minutes:
                    rec.write({
                        'date_signed': self.start_date
                    })
                search_sampling_record = self.env['sampling.record'].search([('signed_contract_id', '=', rex.id)])
                for rec in search_sampling_record:
                    rec.write({
                        'date_sign': self.start_date
                    })

        # for rex in self:
        #     if 'state' not in vals:
        #         if rex.state in ['processing','canceled']:
        #             raise ValidationError(_('You cannot change the values while in the processing/canceled state'))

        if 'order_id' in vals:
            for rec in self:
                if rec.order_id:
                    rec.signed_contract_line_ids.filtered(lambda x: x.check_order_ref == True).with_context(
                        allow_unlink=True).unlink()
                    for line in rec.order_id.order_line:
                        vals = {
                            'product_id': line.product_template_id.id,
                            'product_qty': line.product_uom_qty,
                            'frequency': line.frequency,
                            'product_uom_id': line.product_uom.id,
                            'price_unit': line.price_unit,
                            'tax_id': line.tax_id,
                            'sequence': line.sequence,
                            'name': line.name,
                            'display_type': line.display_type,
                            'check_order_ref': True,
                        }
                        rec.signed_contract_line_ids = [(0, 0, vals)]
                else:
                    rec.signed_contract_line_ids.filtered(lambda x: x.check_order_ref == True).with_context(
                        allow_unlink=True).unlink()
        return res

    @api.constrains('id_contract')
    def _check_id_contract_unique(self):
        for rec in self:
            if rec.id_contract:
                exists = self.search([('id_contract', '=', rec.id_contract), ('id', '!=', rec.id)])
                if exists:
                    raise ValidationError(_('The ID Contract of the Signed Contract must be unique!'))

    def action_view_recommend_payment(self):
        result = {
            "type": "ir.actions.act_window",
            "res_model": "recommend.payment",
            "name": _("Recommend payment"),
            'view_mode': 'tree,form',
            'domain': [('id', 'in', self.recommend_payment_ids.ids)],
            'context': {
                'default_signed_contract_id': self.id,
                'default_sale_id': self.order_id.id,
            }
        }
        return result

    def action_recommend_payment(self):
        result = {
            "type": "ir.actions.act_window",
            "res_model": "recommend.payment",
            "name": _("Recommend payment"),
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_active_model': 'sale.order',
                'default_signed_contract_id': self.id,
                'default_sale_id': self.order_id.id,
            }
        }
        return result

    def cron_id_contract(self):
        signed_contract_ids = self.search(
            [('id_contract', '=', False), ('state', 'not in', ('processing', 'canceled'))])
        for signed in signed_contract_ids:
            signed.sudo().write({
                'id_contract': signed.number_contract
            })

    def action_new(self):
        return self.write({'state': 'new'})

    def action_completion(self):
        return self.write({'state': 'completion'})


class SignedContractLine(models.Model):
    _name = 'signed.contract.line'
    _description = 'SCL'

    signed_contract_id = fields.Many2one('signed.contract')
    stt = fields.Integer('STT', compute="_compute_stt_number")
    product_id = fields.Many2one('product.template', 'Product')
    description = fields.Char('Description')
    product_qty = fields.Float('Quantity', default=1.0)
    frequency = fields.Float('Frequency')
    product_uom_id = fields.Many2one('uom.uom', 'Uom')
    price_unit = fields.Float('Price unit', default=0.0)
    tax_id = fields.Many2many('account.tax', string='Tax')
    price_subtotal = fields.Monetary('Price Subtotal', compute="_compute_amount")
    price_total = fields.Monetary('Price Total', compute="_compute_amount")
    price_tax = fields.Monetary('Price Tax', compute="_compute_amount")
    currency_id = fields.Many2one('res.currency', string='Account Currency',
                                  help="Forces all journal items in this account to have a specific currency (i.e. bank journals). If no currency is set, entries can use any currency.")
    name = fields.Char('Description')
    display_type = fields.Selection([
        ('line_section', "Section"),
        ('line_note', "Note")], default=False)
    sequence = fields.Integer()
    check_order_ref = fields.Boolean('')

    def write(self, vals):
        res = super(SignedContractLine, self).write(vals)

        for rec in self:
            if rec.check_order_ref:
                raise ValidationError(_('You are not allowed to correct orders'))

        return res

    def unlink(self):
        for res in self:
            if not self._context.get('allow_unlink'):
                if res.check_order_ref:
                    raise ValidationError(_('You are not allowed to correct delete orders'))

        return super(SignedContractLine, self).unlink()

    def _compute_stt_number(self):
        for res in self:
            stt = 0
            array = []
            res.stt = 0
            search = self.search([('signed_contract_id', '=', res.signed_contract_id.id), ('display_type', '=', False)])
            if search:
                for se in search:
                    stt += 1
                    if res.id == se.id:
                        res.stt = stt

    @api.depends('product_qty', 'price_unit', 'frequency', 'signed_contract_id.have_frequency')
    def _compute_amount(self):
        for res in self:
            price_subtotal = res.product_qty * res.price_unit if not res.signed_contract_id.have_frequency else res.product_qty * res.price_unit * res.frequency
            # if 
            # total = 0.0
            # if res.product_qty:
            #     if res.price_unit:
            #         total = res.product_qty * res.price_unit
            # if res.signed_contract_id and res.signed_contract_id.have_frequency:
            #     total += total * res.frequency

            res.price_subtotal = price_subtotal

    @api.onchange('product_id')
    def change_uom(self):
        for res in self:
            if res.product_id.uom_id:
                res.product_uom_id = res.product_id.uom_id
            else:
                res.product_uom_id = False


class GiayUyQuyen(models.Model):
    _name = 'giay.uy.quyen'
    _description = 'Giay Uy Quyen'

    # previous SQL constraint removed and replaced by Python @api.constrains implementation above

    @api.constrains('active_status')
    def _check_unique_active(self):
        # Ensure only one record is active
        active_records = self.search_count([('active_status', '=', True)])
        if active_records > 1:
            raise ValidationError(_("Chỉ có duy nhất một giấy ủy quyền được kích hoạt."))

    name = fields.Char(string='Giấy ủy quyền')
    active_status = fields.Boolean(string='Kích hoạt')
