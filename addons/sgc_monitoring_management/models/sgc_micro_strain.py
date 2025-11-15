# -*- coding: utf-8 -*-
from odoo import models, fields

class SgcMicroStrain(models.Model):
    _name = 'sgc.micro.strain'
    _description = 'Quản lý Chủng Vi sinh (Sheet 7)'
    
    code = fields.Char(string='MÃ CHỦNG VI SINH', required=True, copy=False)

    # === THAY ĐỔI Ở ĐÂY ===
    company_id = fields.Many2one(
        'res.company', 
        string='Công ty', 
        default=lambda self: self.env.company
    ) # Bỏ 'required=True' để cho phép dữ liệu chung (public)
    # === KẾT THÚC THAY ĐỔI ===
    
    department_id = fields.Many2one('hr.department', string='Mã phòng ban')
    science_name = fields.Char(string='Tên Khoa Học', required=True)
    collection_code = fields.Char(string='Mã Thu Thập (ATCC/NCTC)')
    last_culture_date = fields.Date(string='Ngày Cấy Chuyển Gần Nhất')
    culture_limit = fields.Integer(string='Giới Hạn Cấy (Chuyển)')
    storage_status = fields.Selection([
        ('frozen', 'Bảo quản đông (-80°C)'),
        ('agar', 'Cấy chuyển trên thạch'),
    ], string='Tình trạng Bảo quản')
    responsible_user_id = fields.Many2one('res.users', string='NGƯỜI PHỤ TRÁCH')
    note = fields.Text(string='GHI CHÚ')
    image = fields.Image(string='Ảnh nhận biết')

    _sql_constraints = [
        ('code_uniq', 'unique(code, company_id)', 'Mã chủng vi sinh phải là duy nhất cho mỗi công ty!')
    ]
