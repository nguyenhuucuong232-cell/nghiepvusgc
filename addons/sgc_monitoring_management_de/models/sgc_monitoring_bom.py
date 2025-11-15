# -*- coding: utf-8 -*-
from odoo import models, fields

class SgcMonitoringBom(models.Model):
    _name = 'sgc.monitoring.bom'
    _description = 'Định mức vật tư/thiết bị (Sheet 2: BOM)'

    test_id = fields.Many2one('sgc.monitoring.test', string='Chỉ tiêu', ondelete='cascade', required=True)
    
    # === THAY ĐỔI Ở ĐÂY ===
    # Lấy company_id từ Chỉ tiêu (test_id)
    company_id = fields.Many2one(
        'res.company', 
        related='test_id.company_id', 
        store=True, 
        string='Công ty'
    )
    # === KẾT THÚC THAY ĐỔI ===
    
    department_id = fields.Many2one('hr.department', string='Mã phòng ban')
    equipment_id = fields.Many2one('maintenance.equipment', string='Mã thiết bị chính')
    product_id = fields.Many2one('product.product', string='Vật Tư/Hóa Chất/Dụng cụ')
    consumption_rate = fields.Float(string='Định mức tiêu thụ')
    consumption_uom_id = fields.Many2one('uom.uom', string='Đơn vị tiêu thụ')
    machine_run_time = fields.Float(string='Thời gian 1 chu trình máy (phút)')
    setup_time = fields.Float(string='Thời gian thao tác thiết lập (phút)')
    sop_id = fields.Many2one('sgc.monitoring.sop', string='Mã quy trình')
    stage_id = fields.Many2one('sgc.monitoring.stage', string='Mã công đoạn')
    status = fields.Selection([
        ('active', 'Hoạt động'),
        ('draft', 'Thử nghiệm'),
        ('retired', 'Ngừng sử dụng'),
    ], string='Trạng thái', default='active')
    note = fields.Text(string='Ghi chú đặc biệt')
