# -*- coding: utf-8 -*-
from odoo import api, fields, models, _, Command
from odoo.exceptions import ValidationError
from odoo.osv import expression


class ResPartner(models.Model):
    _inherit = 'res.partner'

    sale_order_template_id = fields.Many2one('sale.order.template', 'Order template')
    is_user_contact = fields.Boolean('Is The User Contact?', readonly=True, default=False)
    domain_team_id = fields.Many2many(
        'crm.team', compute='_compute_domain_team_id')
    team_id = fields.Many2one('crm.team', domain='[("id", "in", domain_team_id)]')
    fax = fields.Char('Fax')
    customer_code = fields.Char('Customer Code')

    # def mail_partner_format(self, fields=None):
    # 	partners_format = dict()
    # 	if not fields:
    # 		fields = {'id': True, 'name': True, 'email': True,'customer_code': True, 'active': True, 'im_status': True, 'user': {}}
    # 	for partner in self:
    # 		data = {}
    # 		if 'id' in fields:
    # 			data['id'] = partner.id
    # 		if 'name' in fields:
    # 			data['name'] = partner.name
    # 		if 'email' in fields:
    # 			data['email'] = partner.email
    # 		if 'customer_code' in fields:
    # 			data['customer_code'] = partner.customer_code
    # 		if 'active' in fields:
    # 			data['active'] = partner.active
    # 		if 'im_status' in fields:
    # 			data['im_status'] = partner.im_status
    # 		if 'user' in fields:
    # 			internal_users = partner.user_ids - partner.user_ids.filtered('share')
    # 			main_user = internal_users[0] if len(internal_users) > 0 else partner.user_ids[0] if len(partner.user_ids) > 0 else self.env['res.users']
    # 			data['user'] = {
    # 				"id": main_user.id,
    # 				"isInternalUser": not main_user.share,
    # 			} if main_user else [('clear',)]
    # 		if 'guest' in self.env.context or not self.env.user._is_internal():
    # 			data.pop('email', None)
    # 		partners_format[partner] = data
    # 	return partners_format

    @api.model
    def get_mention_suggestions(self, search, limit=8, channel_id=None):
        """ Return 'limit'-first partners' such that the name or email matches a 'search' string.
            Prioritize partners that are also (internal) users, and then extend the research to all partners.
            If channel_id is given, only members of this channel are returned.
            The return format is a list of partner data (as per returned by `mail_partner_format()`).
        """
        search_dom = expression.OR([[('name', 'ilike', search)], [('email', 'ilike', search)], [('customer_code', 'ilike', search)]])
        search_dom = expression.AND([[('active', '=', True), ('type', '!=', 'private')], search_dom])
        if channel_id:
            search_dom = expression.AND([[('channel_ids', 'in', channel_id)], search_dom])
        domain_is_user = expression.AND([[('user_ids', '!=', False), ('user_ids.active', '=', True)], search_dom])
        priority_conditions = [
            expression.AND([domain_is_user, [('partner_share', '=', False)]]),  # Search partners that are internal users
            domain_is_user,  # Search partners that are users
            search_dom,  # Search partners that are not users
        ]
        partners = self.env['res.partner']
        for domain in priority_conditions:
            remaining_limit = limit - len(partners)
            if remaining_limit <= 0:
                break
            partners |= self.search(expression.AND([[('id', 'not in', partners.ids)], domain]), limit=remaining_limit)
        partners_format = partners.mail_partner_format()
        if channel_id:
            member_by_partner = {member.partner_id: member for member in self.env['mail.channel.member'].search([('channel_id', '=', channel_id), ('partner_id', 'in', partners.ids)])}
            for partner in partners:
                partners_format.get(partner)['persona'] = {
                    'channelMembers': [('insert', member_by_partner.get(partner)._mail_channel_member_format(fields={'id': True, 'channel': {'id'}, 'persona': {'partner': {'id'}}}).get(
                        member_by_partner.get(partner)))],
                }
        return list(partners_format.values())

    # Tìm kiếm khách hàng dựa trên tên hoặc mã khách hàng và trả về kết quả tên người dùng
    @api.model
    def name_search(self, name, args=None, operator='ilike', limit=100):
        if args is None:
            args = []
        if name:
            domain = ['|', ('name', operator, name), ('customer_code', operator, name)]
            partners = self.search(domain + args, limit=limit)
        else:
            partners = self.search(args, limit=limit)
        return partners.name_get()

    # KHông cho tạo cùng 1 customer_code
    @api.constrains('customer_code')
    def _check_unique_customer_code(self):
        for partner in self:
            if partner.customer_code:
                duplicate_partners = self.search([('customer_code', '=', partner.customer_code), ('id', '!=', partner.id)])
                if duplicate_partners:
                    raise ValidationError(_('Customer code already exists!'))

    @api.depends('user_id')
    def _compute_domain_team_id(self):
        for partner in self:
            team_ids = self.env['crm.team'].search(['|', ('member_ids', 'in', partner.user_id.ids), ('user_id', '=', partner.user_id.id)])
            partner.domain_team_id = team_ids.ids

    @api.onchange('user_id')
    def _onchange_user_id(self):
        if self.team_id not in self.domain_team_id:
            self.team_id = self.domain_team_id.ids[0] if self.domain_team_id.ids else False

        elif self.team_id in self.domain_team_id:
            pass

    def cron_res_partner_update_team_id(self):
        partner_ids = self.search([
            ('user_id', '!=', False),
            ('team_id', '=', False),
            ('domain_team_id', '!=', False)
        ])
        for partner in partner_ids:
            if partner.team_id not in partner.domain_team_id:
                partner.team_id = partner.domain_team_id.ids[0] if partner.domain_team_id.ids else False
