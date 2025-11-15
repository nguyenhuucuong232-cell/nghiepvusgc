from odoo import _, api, fields, models
from odoo.exceptions import UserError, ValidationError


class ConfirmAcceptanceWizard(models.TransientModel):
    _name = 'confirm.acceptance.wizard'

    contract_id = fields.Many2one('signed.contract', string='Contract')
    message = fields.Text(string='Message', readonly=True)

    def action_confirm(self):
        """
        Process the confirmation of an action related to contract acceptance.
                This method ensures that the current record is singular, retrieves the associated contract, and processes the sale order lines marked for acceptance. It creates acceptance minute details for each line, updates the contract state based on the number of accepted lines, and returns True upon successful execution.
                Returns:
                    bool: True if the action is successfully confirmed.
        """
        self.ensure_one()
        contract = self.contract_id
        sale_order_lines = contract.order_line
        if not sale_order_lines:
            raise ValidationError(_('No sale order lines are marked for acceptance.'))

        # acceptance_minute = self.env['co.acceptance.minute.detail'].search([('acceptance_minute_id.signed_contract_id', '=', contract.id)])
        # existing_lines = acceptance_minute.mapped('product_id')

        acceptance_minute_details = []
        for line in sale_order_lines:
            frequency = line.frequency if contract.have_frequency else 1
            if line.display_type in ['line_section', 'line_note']:
                detail = {
                    'display_type': line.display_type,
                    'name': line.name,
                    'display_name': line.display_name
                }
                acceptance_minute_details.append(detail)
            elif line.acceptance_frequency < line.frequency:
                detail = {
                    'sale_line_id': line.id,
                    'display_type': line.display_type,
                    'product_id': line.product_id.id,
                    'service_id': line.service_id.id or False,
                    'name': line.name,
                    'product_uom_qty': line.product_uom_qty,
                    'product_uom_id': line.product_uom.id,
                    'frequency_remain':frequency - line.acceptance_frequency,
                    'frequency': frequency - line.acceptance_frequency,
                    'tax_id': [(6, 0, line.tax_id.ids)]
                }
                # if line.product_id in existing_lines:
                #     continue
                acceptance_minute_details.append(detail)

        if acceptance_minute_details:
            acceptance = self.env['acceptance.minute'].create({
                'state': 'new',
                'signed_contract_id': contract.id,
                'partner_id': contract.partner_id.id,
                'acceptance_minute_detail_ids': [(0, 0, detail) for detail in acceptance_minute_details],
            })

            result = {
                "type": "ir.actions.act_window",
                "res_model": "acceptance.minute",
                "res_id": acceptance.id,
                "name": _("Acceptance minute"),
                'view_mode': 'form',
            }

        # Update contract state
        order_lines = contract.order_id.order_line
        contract.state = 'acceptance' if len(sale_order_lines) == len(order_lines) else 'partial_acceptance'

        return result


