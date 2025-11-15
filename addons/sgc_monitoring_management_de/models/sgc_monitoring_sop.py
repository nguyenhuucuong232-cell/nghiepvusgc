# -*- coding: utf-8 -*-
from odoo import models, fields

class SgcMonitoringSop(models.Model):
    _name = 'sgc.monitoring.sop'
    _description = 'Quản lý Quy trình (Sheet 4: SOP)'

    code = fields.Char(string='MÃ SOP (KEY)', required=True, copy=False)
    
    # === THAY ĐỔI Ở ĐÂY ===
    company_id = fields.Many2one(
        'res.company', 
        string='Công ty', 
        default=lambda self: self.env.company
    ) # Bỏ 'required=True' để cho phép dữ liệu chung (public)
    # === KẾT THÚC THAY ĐỔI ===
    
    name = fields.Char(string='Tên Quy Trình Đầy Đủ', required=True)
    sample_type = fields.Char(string='Loại Mẫu Áp Dụng')
    version = fields.Char(string='Phiên Bản Hiện Tại', default='1.0')
    release_date = fields.Date(string='Ngày Ban Hành Lần Cuối')
    reference_standard = fields.Char(string='Mã Tiêu Chuẩn Tham Chiếu')
    attachment_id = fields.Many2one('ir.attachment', string='Mã Tài Liệu Đính Kèm')
    authoring_department_id = fields.Many2one('hr.department', string='Phòng Ban Soạn Thảo')
    
    _sql_constraints = [
        ('code_uniq', 'unique(code, company_id)', 'Mã SOP phải là duy nhất cho mỗi công ty!')
    ]
