from odoo import fields, models, api


class AccountPayment(models.Model):
    _inherit = 'account.payment'

    recommend_payment_id = fields.Many2one('recommend.payment', string='Recommend Payment', readonly=True)

    # def action_draft(self):
    #     if self.recommend_payment_id:
    #         self.recommend_payment_id.state = 'new'
    #
    #     super().action_draft()
