from odoo import models, fields, api, _, Command
from odoo.exceptions import UserError, ValidationError

class WizardCreateSample(models.TransientModel):
    _name = 'wizard.create.sample'
    _description = 'Wizard Create Sample'

    sale_id = fields.Many2one('sale.order','Sale order')
    signed_contact_id = fields.Many2one('signed.contract','Signed contact', domain="[('order_id','=', sale_id)]", required=True)

    def action_confirm(self):
        if self.signed_contact_id:
            sampling_record_id = self.env['sampling.record'].with_context(create_order_line=True).create({
                'signed_contract_id': self.signed_contact_id.id,
            })
            result = {
                "type": "ir.actions.act_window",
                "res_model": "sampling.record",
                "res_id": sampling_record_id.id,
                "name": "Sampling Record",
                'view_mode': 'form',
            }
            return result