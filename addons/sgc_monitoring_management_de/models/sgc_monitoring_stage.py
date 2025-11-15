# -*- coding: utf-8 -*-
from odoo import models, fields

class SgcMonitoringStage(models.Model):
    _name = 'sgc.monitoring.stage'
    _description = 'Quản lý Công đoạn (Sheet 3)'

    code = fields.Char(string='Mã công đoạn', required=True, copy=False)
    
    # === THAY ĐỔI Ở ĐÂY ===
    company_id = fields.Many2one(
        'res.company', 
        string='Công ty', 
        default=lambda self: self.env.company
    ) # Bỏ 'required=True' để cho phép dữ liệu chung (public)
    # === KẾT THÚC THAY ĐỔI ===
    
    department_id = fields.Many2one('hr.department', string='Phòng Ban thực hiện')
    sop_id = fields.Many2one('sgc.monitoring.sop', string='Mã quy trình (SOP)')
    name = fields.Char(string='Tên công đoạn', required=True)
    activity_type = fields.Selection([
        ('lab', 'LAB (Phòng thí nghiệm)'),
        ('field', 'FIELD (Hiện trường)'),
        ('admin', 'ADMIN (Văn phòng)'),
    ], string='Loại Hoạt Động', default='lab')
    work_location = fields.Char(string='Vị Trí Làm Việc Chuẩn')
    required_skill = fields.Char(string='Yêu Cầu Chứng Chỉ/Kỹ Năng')
    safety_note = fields.Text(string='Ghi Chú An Toàn / Yêu cầu bảo hộ')
    note = fields.Text(string='Ghi chú khác')
    
    _sql_constraints = [
        ('code_uniq', 'unique(code, company_id)', 'Mã công đoạn phải là duy nhất cho mỗi công ty!')
    ]
