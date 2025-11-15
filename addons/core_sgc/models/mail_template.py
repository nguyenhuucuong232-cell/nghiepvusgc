# -*- coding: utf-8 -*-
from odoo import api, fields, models, _, Command
from odoo.exceptions import UserError
import base64
import collections
from odoo.tools import is_html_empty
from odoo.tools.safe_eval import safe_eval, time
import logging
_logger = logging.getLogger(__name__)


class MailTemplate(models.Model):
    _inherit = 'mail.template'

    pdf1_ids = fields.Many2many(
        'ir.actions.report', relation='pdf1_template_ir_actions_report_rel',
        column1='mail_template_id',
        column2='ir_actions_report_id',
        string='Dynamic Reports',
        domain="[('model', '=', model)]")
    pdf2_ids = fields.Many2many(
        'ir.actions.report', relation='pdf2_template_ir_actions_report_rel',
        column1='mail_template_id',
        column2='ir_actions_report_id',
        string='Dynamic Reports',
        domain="[('model', '=', model)]")

    def _generate_template_attachments(self, res_ids, render_fields, render_results=None):
        _logger.warning("===========START GEN")
        render_res = super(MailTemplate, self.with_context(is_sale_order=False))._generate_template_attachments(res_ids, render_fields,
                                                                       render_results=render_results)
        context = self._context
        if context.get('is_sale_order') and context.get('active_model') == 'sale.order':
            pdf_reports = {
                'pdf1_ids': self.env.ref('biz_client_hsevn.report_bg_mau_atmt'),
                # 'pdf2_ids': self.env.ref('biz_client_hsevn.report_bg_mau_mtld')
            }
            print("==========>PDF CHECK MAIL")

            for res_id in res_ids:
                values = render_results.setdefault(res_id, {})
                for attachment_field, pdf_report in pdf_reports.items():
                    # generate content
                    if pdf_report.report_type in ['qweb-html', 'qweb-pdf']:
                        report_content, report_format = self.env['ir.actions.report']._render_qweb_pdf(pdf_report,
                                                                                                       [res_id])
                    else:
                        render_res = self.env['ir.actions.report']._render(pdf_report, [res_id])
                        if not render_res:
                            raise UserError(_('Unsupported report type %s found.', pdf_report.report_type))
                        report_content, report_format = render_res

                    report_content = base64.b64encode(report_content)

                    # generate name
                    report_name = safe_eval(pdf_report.print_report_name,
                                            {'object': self.env[self.model].browse(res_id),
                                             'time': time}) if pdf_report.print_report_name else _('Report')
                    extension = "." + report_format
                    if not report_name.endswith(extension):
                        report_name += extension

                    if not isinstance(values.get(attachment_field), list):
                        values[attachment_field] = []
                    values[attachment_field].append((report_name, report_content))

            # hook for attachments-specific computation, used currently only for accounting
            if hasattr(self.env[self.model], '_process_attachments_for_template_post'):
                records_attachments = self.env[self.model].browse(res_ids)._process_attachments_for_template_post(self)
                for res_id, additional_attachments in records_attachments.items():
                    if additional_attachments:
                        for attachment_field in pdf_reports.keys():
                            if additional_attachments.get(attachment_field):
                                if not isinstance(render_results[res_id].get(attachment_field), list):
                                    render_results[res_id][attachment_field] = []
                                render_results[res_id][attachment_field].extend(
                                    additional_attachments[attachment_field])

        _logger.warning("===========END GEN")
        return render_res

    def _generate_template(self, res_ids, render_fields, find_or_create_partners=False):
        template_values = super(MailTemplate, self.with_context(is_sale_order=False))._generate_template(res_ids, render_fields)
        context = self._context
        if context.get('is_sale_order') and context.get('active_model') == 'sale.order':
            print("======>_generate_template")
            # self.id = 'dfjsv'
            # raise UserError("======>_generate_template")
            render_results = collections.defaultdict(dict)
            render_fields_set = set(render_fields)
            # pdf_fields = {'pdf1_ids', 'pdf2_ids'}
            pdf_fields = {'pdf1_ids'}

            if render_fields_set & pdf_fields:
                for _lang, (template, template_res_ids) in self._classify_per_lang(res_ids).items():
                    template._generate_template_attachments(
                        template_res_ids,
                        render_fields_set,
                        render_results=render_results
                    )

            for res_id, values in render_results.items():
                if 'pdf1_ids' in values:
                    template_values[res_id]['pdf1_ids'] = values['pdf1_ids']
                # if 'pdf2_ids' in values:
                #     template_values[res_id]['pdf2_ids'] = values['pdf2_ids']

        return template_values

    # def _generate_template_attachments(self, res_ids, render_fields, render_results=None):
    #     context = self._context
    #     render_res = super(MailTemplate, self)._generate_template_attachments(res_ids, render_fields, render_results=None)
    #     if context.get('is_sale_order'):
    #         for res_id in res_ids:
    #             values = render_results.setdefault(res_id, {})
    #             values['pdf1_ids'] = []
    #             values['pdf2_ids'] = []
    #
    #             # generate attachments (reports)
    #             pdf1_report = self.env.ref('biz_client_hsevn.report_bg_mau_atmt')
    #             pdf2_report = self.env.ref('biz_client_hsevn.report_bg_mau_mtld')
    #             for pdf_report, attachment_field in [(pdf1_report, 'pdf1_ids'),
    #                                                 (pdf2_report, 'pdf2_ids')]:
    #                 # generate content
    #                 if pdf_report.report_type in ['qweb-html', 'qweb-pdf']:
    #                     report_content, report_format = self.env['ir.actions.report']._render_qweb_pdf(pdf_report, [res_id])
    #                 else:
    #                     render_res = self.env['ir.actions.report']._render(pdf_report, [res_id])
    #                     if not render_res:
    #                         raise UserError(_('Unsupported report type %s found.', pdf_report.report_type))
    #                     report_content, report_format = render_res
    #                 report_content = base64.b64encode(report_content)
    #                 # generate name
    #                 if pdf_report.print_report_name:
    #                     report_name = safe_eval(
    #                         pdf_report.print_report_name,
    #                         {
    #                             'object': self.env[self.model].browse(res_id),
    #                             'time': time,
    #                         }
    #                     )
    #                 else:
    #                     report_name = _('Report')
    #                 extension = "." + report_format
    #                 if not report_name.endswith(extension):
    #                     report_name += extension
    #                 values.setdefault(attachment_field, []).append((report_name, report_content))
    #         # hook for attachments-specific computation, used currently only for accounting
    #         if hasattr(self.env[self.model], '_process_attachments_for_template_post'):
    #             records_attachments = self.env[self.model].browse(res_ids)._process_attachments_for_template_post(self)
    #             for res_id, additional_attachments in records_attachments.items():
    #                 if not additional_attachments:
    #                     continue
    #                 if additional_attachments.get('pdf1_ids'):
    #                     render_results[res_id].setdefault('pdf1_ids', []).extend(additional_attachments['pdf1_ids'])
    #     return render_res
    #
    # def _generate_template(self, res_ids, render_fields, find_or_create_partners=False):
    #     context = self._context
    #     template_values = super(MailTemplate, self)._generate_template(res_ids, render_fields)
    #
    #     if context.get('is_sale_order'):
    #         render_results = {}
    #         for _lang, (template, template_res_ids) in self._classify_per_lang(res_ids).items():
    #             if 'pdf1_ids' in set(render_fields):
    #                 template._generate_template_attachments(
    #                     template_res_ids,
    #                     set(render_fields),
    #                     render_results=render_results
    #                 )
    #             if 'pdf2_ids' in set(render_fields):
    #                 template._generate_template_attachments(
    #                     template_res_ids,
    #                     set(render_fields),
    #                     render_results=render_results
    #                 )
    #     return template_values