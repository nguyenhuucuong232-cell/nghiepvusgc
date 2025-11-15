# -*- coding: utf-8 -*-
from odoo import models, fields

class ProductProduct(models.Model):
    _inherit = 'product.product'

    # Thêm trường liên kết với Project Template
    project_template_id = fields.Many2one(
        'project.project',
        string='Project Template',
        domain="[('is_template', '=', True)]",
        help='Project template to use when selling this product'
    )