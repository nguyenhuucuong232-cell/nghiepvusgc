# -*- coding: utf-8 -*-
from odoo import api, fields, models, _, Command

class ResUsers(models.Model):
    _inherit = 'res.users'


    def check_user_access_rights(self, user, model):
        user_groups = user.groups_id
        model_access = self.env['ir.model.access'].search([
            ('group_id', 'in', user_groups.ids),
            ('model_id.model', '=', model)
        ])
        return bool(model_access)
    

    def _cron_update_address_type(self):
        partner_ids = self.search([('partner_id','!=',False),'|',('active','!=',False),('active','=',False)])

        if partner_ids:
            partner_ids.write({
                'type': 'contact',
                'is_user_contact': True
            })


    @api.model_create_multi
    def create(self, vals_list):
        """ Automatically subscribe employee users to default digest if activated """
        users = super(ResUsers, self).create(vals_list)
        partner_ids = users.filtered(lambda u: u.partner_id)
        if partner_ids:
            partner_ids.write({
                'is_user_contact': True
            })

        return users
