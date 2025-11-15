# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError

class CrmArea(models.Model):
	_name = 'crm.area'
	_description = 'Area'

	def _get_default_leader_ids_domain(self):
		leader_ids = self.env['crm.team'].search([
				('user_id','!=', False)
			]).mapped('user_id')
		
		other_leader_ids = self.search([]).mapped('leader_ids')
		leader_ids = leader_ids - other_leader_ids 
		return leader_ids.ids

	name = fields.Char('Department name', required=True)
	# leader_id = fields.Many2one('res.users', 'Team leaders', required=True)	
	leader_ids = fields.Many2many('res.users', 'crm_area_res_user_rel', 'area_id', 'user_id', string='Team leaders', required=True)
	director_id = fields.Many2one('res.users', 'Department Manager', required=True)

	leader_ids = fields.Many2many('res.users', 'crm_area_res_user_rel', 'area_id', 'user_id',domain='[("id", "in", leader_ids_domain)]',string='Team leaders')
	leader_ids_domain = fields.Many2many(
		'res.users', compute='_compute_leader_ids_domain', default=_get_default_leader_ids_domain)
	

	def _compute_leader_ids_domain(self):
		for area in self:
			leader_ids = self.env['crm.team'].search([
				('user_id','!=', False)
			]).mapped('user_id')

			other_leader_ids = self.search([
				('id', '!=', area.id)
			]).mapped('leader_ids')
			# if lead.crm_area_id and lead.crm_area_id.leader_ids:
			# 	team_ids = self.env['crm.team'].search([('user_id', 'in', lead.crm_area_id.leader_ids.ids)])
			leader_ids = leader_ids - other_leader_ids 

			area.leader_ids_domain = leader_ids.ids
	

	@api.model
	def create(self, vals):
		if 'name' in vals and vals.get('name', False):
			self.check_exits_name(vals['name'])

		# if 'director_id' in vals and vals.get('director_id', False):
		# 	self.check_exits_director(vals['director_id'])
		
		area  = super(CrmArea, self).create(vals)
		
		if area.director_id and area.leader_ids:
			team_ids = self.env['crm.team'].search([
				('user_id', 'in', area.leader_ids.ids)
			])
			if team_ids:
				area.update_department_manager(team_ids)
		
		return area

	def write(self, vals):
		if 'name' in vals and vals.get('name', False):
			self.check_exits_name(vals['name'], self.ids)

		# for res in self:
		# 	if 'director_id' in vals and vals.get('director_id', False):
		# 		res.check_exits_director(vals['director_id'],res.ids)

		result = super(CrmArea, self).write(vals)

		for area in self:
			if area.director_id and area.leader_ids:
				team_ids = self.env['crm.team'].search([
					('user_id', 'in', area.leader_ids.ids)
				])
				if team_ids:
					area.update_department_manager(team_ids)
				
		return result

	def unlink(self):
		for area in self:
			if area.director_id and area.leader_ids:
				team_ids = self.env['crm.team'].search([
					('user_id', 'in', area.leader_ids.ids)
				])
				area.update_department_manager(team_ids, remove=True)

		return super(CrmArea,self).unlink()

	def check_exits_name(self, name, ids =False):
		if not name:
			return 

		domain = [('name','=', name)]
		if ids:
			domain += [('id','not in', self.ids)]

		exists = self.search(domain, limit=1)
		if exists:
			raise ValidationError(_('Department name must be unique!'))

	# def check_exits_director(self, director_id, ids=False):
	# 	if not director_id:
	# 		return 

	# 	director = self.env['res.users'].browse(director_id) 
	# 	domain = [('director_id','=', director_id)]
	# 	if ids:
	# 		domain += [('id','not in', self.ids)]

	# 	exists = self.search(domain, limit=1)
	# 	if exists:
	# 		raise ValidationError(_('You have configured %s as Regional Manager at %s, please check again!') % (director.name, exists.name))
	

	def update_department_manager(self, team_ids, remove=False):
		for team in team_ids:
			team.write({
				'department_manager_id': self.director_id.id if not remove else False
			})