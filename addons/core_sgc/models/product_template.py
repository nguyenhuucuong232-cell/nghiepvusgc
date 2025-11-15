# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo import api, fields, models, _
from odoo.tools import float_round, groupby
import datetime


class ProductTemplateHSE(models.Model):
    _inherit = 'product.template'

    is_target = fields.Boolean('Is Target?')

    def cron_uppdate_all_prod(self):
        search_self = self.search([('id','!=',False)])
        for se in search_self:
            se.is_target = True

    def _cron_update_image_product(self):
        if self.env.company.logo:
            search_self = self.with_context(active_test=False).search([])
            search_self.write({
                'image_1920': self.env.company.logo
            })