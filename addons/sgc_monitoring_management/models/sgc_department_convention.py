# -*- coding: utf-8 -*-
from odoo import models, fields

class SgcDepartmentConvention(models.Model):
    _name = 'sgc.department.convention'
    _description = 'Quy ước phòng ban (Sheet 12)'
    
    code = fields.Char(string='Mã Quy ước', required=True)
    name = fields.Char(string='Nội dung quy ước', required=True)
    
    # === THÊM VÀO Ở ĐÂY ===
    company_id = fields.Many2one(
        'res.company', 
        string='Công ty', 
        default=lambda self: self.env.company
    ) # Bỏ 'required=True' để cho phép dữ liệu chung (public)
    # === KẾT THÚC THÊM VÀO ===

    _sql_constraints = [
        ('code_uniq', 'unique(code, company_id)', 'Mã quy ước phải là duy nhất cho mỗi công ty!')
    ]
