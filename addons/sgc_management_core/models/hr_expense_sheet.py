# -*- coding: utf-8 -*-
from odoo import models, fields

class HrExpenseSheet(models.Model):
    # Kế thừa Bảng kê Chi phí
    _inherit = 'hr.expense.sheet'

    # Thêm trường liên kết "Nhiều-đến-Một"
    # Một "Đề nghị Tạm ứng" có thể có nhiều "Bảng kê Hoàn ứng"
    sgc_advance_id = fields.Many2one(
        'sgc.expense.advance', 
        string='Đề nghị Tạm ứng SGC',
        readonly=True,
        copy=False # Không sao chép liên kết này khi nhân bản
    )