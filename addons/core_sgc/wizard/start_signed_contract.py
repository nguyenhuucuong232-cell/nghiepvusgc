from odoo import fields, models, api
from odoo.exceptions import ValidationError


class StartSignedContract(models.TransientModel):
    _name = 'co.start.signed.contract'
    _description = 'Start Signed Contract'

    contract_id = fields.Many2one('signed.contract', string='Contract', readonly=True)
    message = fields.Text(string='Message', readonly=True)

    def action_start_contract(self):
        # Call the action_start method on the contract_id attribute of the current object
        # This likely starts or activates the contract associated with this object
        if self.contract_id.order_id.state != 'sale':
            raise ValidationError("Contract must be in sale state")
        self.contract_id.action_start()