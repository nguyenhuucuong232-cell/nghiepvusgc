from odoo import models, fields, api, _, Command


class MailComposer(models.TransientModel):
    _inherit = 'mail.compose.message'


    pdf1_ids = fields.Many2many(
        'ir.attachment', 'mail_compose_message_pdf2_ir_attachments_rel',
        'wizard_id', 'first_attachment_id', 'PDF 1 Attachments', compute='_compute_attachment_ids', readonly=False, store=True)
    pdf2_ids = fields.Many2many(
        'ir.attachment', 'mail_compose_message_pdf1_ir_attachments_rel',
        'wizard_id', 'first_attachment_id', 'PDF 2 Attachments', compute='_compute_attachment_ids', readonly=False, store=True)
    

    pdf1_checked = fields.Boolean('Quotation of QTMT?', default=False, copy=False)
    pdf2_checked = fields.Boolean('Quotation of MTLD?', default=False, copy=False)


    # @api.onchange('pdf1_checked', 'pdf2_checked')
    @api.onchange('pdf1_checked')
    def onchange_pdf_checked(self):
        print("=======>ONCHANGE")
        context = self._context
        if context.get('is_sale_order') and context.get('active_model') == 'sale.order':

            attachment_ids = []
            if self.pdf1_checked:
                attachment_ids += self.pdf1_ids.ids

            # if self.pdf2_checked:
            #     attachment_ids += self.pdf2_ids.ids

            # Get intersection between current attachments and new attachments
            current_attachment_ids = self.attachment_ids.ids
            intersection = list(set(current_attachment_ids).intersection(set(attachment_ids)))

            # Add all attachments to mail composition
            self.attachment_ids = [(6, 0, attachment_ids)]

            # Remove intersection attachments from mail composition
            if intersection:
                self.attachment_ids -= self.env['ir.attachment'].browse(intersection)
                
    @api.depends('composition_mode', 'model', 'res_domain', 'res_ids', 'template_id')
    def _compute_attachment_ids(self):
        res = super(MailComposer, self.with_context(is_sale_order=False))._compute_attachment_ids()
        context = self._context
        if context.get('is_sale_order') and context.get('active_model') == 'sale.order':
            print("=======>COMPOSER SELF:", self)
            for composer in self:
                res_ids = composer._evaluate_res_ids() or [0]
                if (composer.template_id.attachment_ids and
                    (composer.composition_mode == 'mass_mail' or composer.composition_batch)):
                    composer.attachment_ids = composer.template_id.attachment_ids
                elif composer.template_id and composer.composition_mode == 'comment' and len(res_ids) == 1:
                    rendered_values = composer._generate_template_for_composer(
                        res_ids,
                        ('attachment_ids', 'attachments', 'pdf1_ids'),
                        # ('attachment_ids', 'attachments', 'pdf1_ids', 'pdf2_ids'),
                    )[res_ids[0]]
                    attachment_ids = rendered_values.get('attachment_ids') or []
                    # transform attachments into attachment_ids; not attached to the
                    # document because this will be done further in the posting
                    # process, allowing to clean database if email not send
                    if rendered_values.get('attachments'):
                        attachment_ids += self.env['ir.attachment'].create([
                            {'name': attach_fname,
                             'datas': attach_datas,
                             'res_model': 'mail.compose.message',
                             'res_id': 0,
                             'type': 'binary',    # override default_type from context, possibly meant for another model!
                            } for attach_fname, attach_datas in rendered_values.pop('attachments')
                        ]).ids
                    if attachment_ids:
                        composer.attachment_ids = attachment_ids
                    pdf1_ids = []
                    # pdf2_ids = []
                    for attach_fname, attach_datas in rendered_values.pop('pdf1_ids', []):
                        data_attach = {
                            'name': attach_fname,
                            'datas': attach_datas,
                            'res_model': 'mail.compose.message',
                            'res_id': 0,
                            'type': 'binary',
                        }
                        pdf1_ids.append(self.env['ir.attachment'].create(data_attach).id)

                    # for attach_fname, attach_datas in rendered_values.pop('pdf2_ids', []):
                    #     data_attach = {
                    #         'name': attach_fname,
                    #         'datas': attach_datas,
                    #         'res_model': 'mail.compose.message',
                    #         'res_id': 0,
                    #         'type': 'binary',
                    #     }
                    #     pdf2_ids.append(self.env['ir.attachment'].create(data_attach).id)

                    composer.update({
                        'pdf1_ids': [Command.set(rendered_values.get('pdf1_ids', []) + pdf1_ids)],
                        # 'pdf2_ids': [Command.set(rendered_values.get('pdf2_ids', []) + pdf2_ids)],
                        'attachment_ids': [],
                    })
                elif not composer.template_id:
                    composer.attachment_ids = False
        return res

    def _generate_template_for_composer(self, res_ids, render_fields,
                                        find_or_create_partners=True):
        res = super(MailComposer, self.with_context(is_sale_order=False))._generate_template_for_composer(res_ids, render_fields, find_or_create_partners=True)
        context = self._context
        if context.get('is_sale_order') and context.get('active_model') == 'sale.order':
            print("===========>_generate_template_for_composer")
            self.ensure_one()
            # some fields behave / are named differently on template model
            mapping = {
                'attachments': 'report_template_ids',
                'pdf1_ids': 'pdf1_ids',
                # 'pdf2_ids': 'pdf2_ids',
                'body': 'body_html',
                'partner_ids': 'partner_to',
            }
            template_fields = {mapping.get(fname, fname) for fname in render_fields}
            template_values = self.template_id._generate_template(res_ids, template_fields)
            exclusion_list = ('email_cc', 'email_to') if find_or_create_partners else ()
            mapping = {'body_html': 'body'}
            render_results = {}
            for res_id in res_ids:
                render_results[res_id] = {
                    mapping.get(fname, fname): value
                    for fname, value in template_values[res_id].items()
                    if fname not in exclusion_list and value
                }
            return render_results
        return res