# -*- coding: utf-8 -*-
from odoo import models, fields

class SgcEquipmentAccessory(models.Model):
    _name = 'sgc.equipment.accessory'
    _description = 'Quản lý Phụ kiện (Sheet 6)'

    code = fields.Char(string='Mã Phụ kiện', required=True)
    
    # === THAY ĐỔI Ở ĐÂY ===
    company_id = fields.Many2one(
        'res.company', 
        string='Công ty', 
        default=lambda self: self.env.company
    ) # Bỏ 'required=True' để cho phép dữ liệu chung (public)
    # === KẾT THÚC THAY ĐỔI ===
    
    department_id = fields.Many2one('hr.department', string='Phòng ban quản lý')
    main_equipment_id = fields.Many2one('maintenance.equipment', string='Mã thiết bị chính')
    name = fields.Char(string='Tên phụ kiện', required=True)
    brand_serial_no = fields.Char(string='Tên thương hiệu/ số seri')
    quantity = fields.Float(string='Số lượng', default=1.0)
    storage_location = fields.Char(string='Vị trí cất / bảo quản')
    status = fields.Char(string='Tình trạng thiết bị') 
    responsible_user_id = fields.Many2one('res.users', string='Người phụ trách')
    note = fields.Text(string='Ghi chú')
    image_1 = fields.Image(string='Ảnh nhận biết 1')
    image_2 = fields.Image(string='Ảnh nhận biết 2')
