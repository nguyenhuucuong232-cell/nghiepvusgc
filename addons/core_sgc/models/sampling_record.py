# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo import api, fields, models, _
from odoo.tools import float_round, groupby
from datetime import datetime, timedelta, date
from odoo.exceptions import UserError, ValidationError


class SamplingRecord(models.Model):
    _name = 'sampling.record'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _rec_name = 'number_record'

    active = fields.Boolean(default=True)
    number_record = fields.Char('Number Record', copy=False)
    title = fields.Char("Title")

    date_founded = fields.Datetime('Date Founded')
    project = fields.Char('Project')
    partner_record_id = fields.Many2one('res.partner', 'Customer')
    partner_ids = fields.Many2many('res.partner', string='Partners',
                                   compute="_compute_partner_domain")
    signed_contract_id = fields.Many2one('signed.contract', 'Contract basis', domain="[('state','not in',['new','canceled'])]")
    order_id = fields.Many2one('sale.order', 'Base Report/Order', domain=[('state', 'in', ['sale', 'done'])])
    date_sign = fields.Datetime('Date Sign', compute='compute_contract_signing_date', store=True)
    observing_agency_id = fields.Many2one('res.company', 'Observing agency')
    from_date = fields.Datetime('From Date')
    to_date = fields.Datetime('To Date')
    print_signer = fields.Boolean('Print Signer')
    cp_rep_id = fields.Many2one('hr.employee', 'Company representative')
    cus_rep_id = fields.Many2one('res.partner', 'Customer representative', store=True)
    state = fields.Selection([('new', 'New'), ('processing', 'Processing'), ('done', 'Done'), ('canceled', 'Canceled')], string="State", default="new")
    sampling_record_line_ids = fields.One2many('sampling.record.line', 'sampling_record_id', string="Sampling criteria")
    start_date = fields.Datetime('Start Date', readonly=False)
    content = fields.Html('Content minutes')
    customer_code = fields.Char('Customer Code', related="partner_record_id.customer_code")

    @api.constrains('number_record')
    def _check_number_record_unique(self):
        for rec in self:
            if rec.number_record:
                exists = self.search([('number_record', '=', rec.number_record), ('id', '!=', rec.id)])
                if exists:
                    raise ValidationError(_('The Number Record of the Sampling Record must be unique!'))

    @api.onchange('partner_record_id')
    def onchange_partner_record_id(self):
        for rec in self:
            if rec.partner_record_id:
                rec.cus_rep_id = rec.partner_record_id
            else:
                rec.cus_rep_id = False

    @api.depends('partner_record_id')
    def _compute_partner_domain(self):
        for res in self:
            array = []
            res.partner_ids = False
            if res.partner_record_id:
                array.append(res.partner_record_id.id)
                search_partner = self.env['res.partner'].search([('parent_id', '=', res.partner_record_id.id)])
                for se in search_partner:
                    array.append(se.id)
            if array:
                res.partner_ids = [(6, 0, array)]

    def compute_contract_signing_date(self):
        for rec in self:
            if rec.signed_contract_id:
                rec.date_sign = rec.signed_contract_id.start_date

    @api.onchange('from_date')
    def check_date_from(self):
        for res in self:
            if res.date_founded:
                if res.from_date < res.date_founded:
                    raise ValidationError(_('The field from the date must be greater than or equal to the date of creation'))

    @api.onchange('to_date')
    def check_date_to(self):
        for res in self:
            if res.from_date:
                if res.to_date < res.from_date:
                    raise ValidationError(_('The field to the date must be greater than or equal to the from date'))

    @api.onchange('observing_agency_id')
    def onchange_observing_agency(self):
        for res in self:
            if res.observing_agency_id:
                res.cp_rep_id = res.observing_agency_id.represent_id
            else:
                res.cp_rep_id = False

    @api.onchange('signed_contract_id')
    def onchange_signed_contract(self):
        for res in self:
            if res.signed_contract_id:
                signed_contract_id = res.signed_contract_id
                if res.sampling_record_line_ids:
                    res.sampling_record_line_ids.unlink()
                res.signed_contract_id = signed_contract_id
                res.project = res.signed_contract_id.content_contract
                res.partner_record_id = res.signed_contract_id.partner_id
                res.observing_agency_id = res.signed_contract_id.company_id
                res.date_sign = res.signed_contract_id.start_date
                res.cp_rep_id = res.observing_agency_id.represent_id
                res.cus_rep_id = res.signed_contract_id.represent_partner_id
                vals = []
                stt = 1
                for line in res.signed_contract_id.signed_contract_line_ids.filtered(lambda x: x.product_id.is_target == True):
                    vals.append({
                        'stt': stt,
                        'product_id': line.product_id.id,
                        'quantity': line.product_qty,
                        'uom_id': line.product_uom_id.id
                    })
                    stt += 1
                res.sampling_record_line_ids = [(0, 0, v) for v in vals]
            else:
                if res.sampling_record_line_ids:
                    res.sampling_record_line_ids.unlink()
                res.project = False
                res.partner_record_id = False
                res.observing_agency_id = False
                res.date_sign = False
                res.cp_rep_id = False
                res.cus_rep_id = False

    # @api.onchange('order_id')
    # def onchange_order(self):
    #     for res in self:
    #         search_empl = self.env['hr.employee'].search([('name','=','Nguyễn Hữu Dương')],limit=1)
    #         if res.order_id:
    #             order_id = res.order_id
    #             if res.sampling_record_line_ids:
    #                 res.sampling_record_line_ids.unlink()
    #             res.order_id = order_id
    #             res.project = res.order_id.quote_content
    #             res.partner_record_id = res.order_id.partner_id
    #             res.observing_agency_id = self.env.company
    #             res.date_sign = res.order_id.date_order
    #             res.cp_rep_id = self.env.company.represent_id
    #             res.cus_rep_id = res.order_id.contact_id
    #             vals = []
    #             stt = 1
    #             for line in res.order_id.order_line.filtered(lambda x: x.product_template_id.is_target == True):
    #                 vals.append({
    #                     'stt': stt,
    #                     'product_id': line.product_template_id.id,
    #                     'quantity': line.product_uom_qty,
    #                 })
    #                 stt += 1
    #             res.sampling_record_line_ids = [(0,0,v) for v in vals]
    #         else:
    #             if res.sampling_record_line_ids:
    #                 res.sampling_record_line_ids.unlink()
    #             res.project = False
    #             res.partner_record_id = False
    #             res.observing_agency_id = False
    #             res.date_sign = False
    #             res.cp_rep_id = False
    #             res.cus_rep_id = False

    def action_start(self):
        # self.env.ref('module_name.action_student_id_card').report_action(None, data=data)
        self.write({
            'state': 'processing',
            'start_date': datetime.now()
        })

    def action_cancel(self):
        self.write({
            'state': 'canceled'
        })

    @api.model
    def create(self, vals):
        context = self._context
        res = super(SamplingRecord, self).create(vals)

        if context.get('create_order_line'):
            search_empl = self.env['hr.employee'].search([('name', '=', 'Nguyễn Hữu Dương')], limit=1)

            # if res.order_id:
            #     res.project = res.order_id.quote_content
            #     res.partner_record_id = res.order_id.partner_id
            #     res.observing_agency_id = self.env.company
            #     res.date_sign = res.order_id.date_order
            #     res.cp_rep_id = self.env.company.represent_id
            #     res.cus_rep_id = res.order_id.contact_id
            #     vals = []
            #     stt = 1
            #     for line in res.order_id.order_line.filtered(lambda x: x.product_template_id.is_target == True):
            #         vals.append({
            #             'stt': stt,
            #             'product_id': line.product_template_id.id,
            #             'quantity': line.product_uom_qty,
            #         })
            #         stt += 1
            #     res.sampling_record_line_ids = [(0,0,v) for v in vals]

            if res.signed_contract_id:
                res.project = res.signed_contract_id.content_contract
                res.partner_record_id = res.signed_contract_id.partner_id
                res.observing_agency_id = res.signed_contract_id.company_id
                res.date_sign = res.signed_contract_id.start_date
                res.cp_rep_id = res.signed_contract_id.represent_employee_id
                res.cus_rep_id = res.signed_contract_id.represent_partner_id
                vals = []
                stt = 1
                for line in res.signed_contract_id.signed_contract_line_ids.filtered(lambda x: x.product_id.is_target == True):
                    vals.append({
                        'stt': stt,
                        'product_id': line.product_id.id,
                        'quantity': line.product_qty,
                        'uom_id': line.product_uom_id.id,
                    })
                    stt += 1
                res.sampling_record_line_ids = [(0, 0, v) for v in vals]

        return res


class SamplingRecordLine(models.Model):
    _name = 'sampling.record.line'

    sampling_record_id = fields.Many2one('sampling.record')
    stt = fields.Char('No.')
    product_id = fields.Many2one('product.template', 'Targets', domain=[('is_target', '=', True)])
    quantity = fields.Float('Quantity', default=1)
    uom_id = fields.Many2one('uom.uom', 'Unit')
    note = fields.Char('Note')
    display_type = fields.Selection([
        ('line_section', "Section"),
        ('line_note', "Note")], default=False)
    sequence = fields.Integer()
    name = fields.Char('Description')

    # @api.depends('product_id')
    # def _compute_uom_id(self):
    #     for res in self:
    #         res.uom_id = False
    #         if res.product_id:
    #             res.uom_id = res.product_id.uom_id
