# -*- coding: utf-8 -*-
from odoo import models, fields

class SgcMonitoringTest(models.Model):
    _name = 'sgc.monitoring.test'
    _description = 'Quản lý Đơn mục chỉ tiêu (Sheet 1)'

    code = fields.Char(string='Mã chỉ tiêu', required=True, copy=False)
    
    # === THAY ĐỔI Ở ĐÂY ===
    company_id = fields.Many2one(
        'res.company', 
        string='Công ty', 
        required=True, 
        default=lambda self: self.env.company
    )
    # === KẾT THÚC THAY ĐỔI ===
    
    department_id = fields.Many2one('hr.department', string='Phòng ban thực hiện')
    
    sample_type = fields.Selection([
        ('nuoc', 'Nước'),
        ('khong_khi', 'Không khí'),
        ('khi_thai', 'Khí thải'),
        ('dat', 'Đất'),
        ('bun', 'Bùn'),
        ('tram_tich', 'Trầm Tích'),
        ('chat_thai', 'Chất thải'),
        ('thuc_pham', 'Thực phẩm'),
        ('mtld', 'MTLĐ'),
    ], string='Nền mẫu')

    method_group = fields.Selection([
        ('hien_truong', 'Hiện trường'),
        ('hoa_ly', 'Hóa lý'),
        ('kim_loai', 'Kim loại'),
        ('huu_co', 'Hữu cơ'),
        ('vi_sinh', 'Vi sinh'),
    ], string='Nhóm phương pháp')
    
    name = fields.Char(string='Tên sản phẩm bán / Tên đầy đủ', required=True)
    short_name = fields.Char(string='Tên viết tắt / tên hóa học')
    uom_id = fields.Many2one('uom.uom', string='Đơn vị tính')
    
    reference_method = fields.Char(string='Phương pháp tham chiếu') 
    lod = fields.Float(string='Giới hạn Phát hiện (LOD)')
    loq = fields.Float(string='Giới hạn Định lượng (LOQ)')
    
    execution_time = fields.Integer(string='Thời gian thực hiện (ngày)')
    price = fields.Float(string='Giá bán')
    
    status = fields.Selection([
        ('active', 'Đang áp dụng'),
        ('draft', 'Đang thử nghiệm'),
        ('retired', 'Ngừng áp dụng'),
    ], string='Tình trạng Phân tích', default='active')

    bom_line_ids = fields.One2many('sgc.monitoring.bom', 'test_id', string='Định mức vật tư (BOM)')

    _sql_constraints = [
        ('code_uniq', 'unique(code, company_id)', 'Mã chỉ tiêu phải là duy nhất cho mỗi công ty!')
    ]
