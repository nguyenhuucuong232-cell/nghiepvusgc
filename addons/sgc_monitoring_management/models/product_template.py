# -*- coding: utf-8 -*-
from odoo import models, fields

class ProductTemplate(models.Model):
    _inherit = 'product.template'
    _description = 'Kế thừa Vật tư, Dụng cụ, Hóa chất (Sheet 9, 10, 11)'

    # === THAY ĐỔI Ở ĐÂY: Xóa 'company_code' ===
    # company_code = fields.Char(string='Mã công ty (NV, SGC)') # <-- XÓA DÒNG NÀY
    # Odoo đã có sẵn trường 'company_id' rồi, chúng ta sẽ dùng nó
    # === KẾT THÚC THAY ĐỔI ===
    
    department_id = fields.Many2one('hr.department', string='Mã phòng ban (QT/ PTH/ PTS)')
    sample_type_usage = fields.Char(string='Nền mẫu sử dụng')
    linked_test_ids = fields.Many2many(
        'sgc.monitoring.test', 
        'product_test_rel', 
        'product_id', 
        'test_id',
        string='Mã chỉ tiêu liên kết'
    )
    full_chemical_name = fields.Char(string='Tên đầy đủ/ tên hóa học')
    short_name = fields.Char(string='Tên gọi tắt')
    product_classification = fields.Selection([
        ('disposable', 'Dùng 1 Lần'),
        ('chemical', 'Hóa chất'),
        ('kit', 'Kit'),
        ('other', 'Khác'),
    ], string='Phân loại VTTN')
    storage_location = fields.Char(string='Vị trí lưu trữ') 
    open_expiration_days = fields.Integer(string='Hạn sử dụng mở nắp (ngày)')
    cas_code = fields.Char(string='Mã CAS/Mã An toàn (cho hóa chất)')
    responsible_user_id = fields.Many2one('res.users', string='Người phụ trách chính')
    image_1 = fields.Image(string='Ảnh nhận diện 1')
    image_2 = fields.Image(string='Ảnh nhận diện 2')
