# -*- coding: utf-8 -*-
from odoo import models, fields, api, _ 
from odoo.exceptions import UserError 

class MaintenanceEquipment(models.Model):
    _inherit = 'maintenance.equipment'
    _description = 'Kế thừa Thiết bị (Sheet 5)'

    # === THAY ĐỔI Ở ĐÂY: Xóa 'company_code' ===
    # company_code = fields.Char(string='Mã công ty') # <-- XÓA DÒNG NÀY
    # Odoo đã có sẵn trường 'company_id' rồi, chúng ta sẽ dùng nó
    # === KẾT THÚC THAY ĐỔI ===
    
    department_id = fields.Many2one('hr.department', string='Mã phòng ban') 
    old_code = fields.Char(string='Mã thiết bị cũ')
    initial_cost = fields.Float(string='Chi phí ban đầu') 
    purchase_date = fields.Date(string='Ngày mua') 
    depreciation_rate = fields.Float(string='Tỷ lệ khấu hao (%)')
    fixed_location = fields.Char(string='Vị trí cố định')
    calibration_cert_file = fields.Many2one('ir.attachment', string='File chứng nhận hiệu chuẩn')
    image_1 = fields.Image(string='Ảnh nhận biết 1')
    image_2 = fields.Image(string='Ảnh nhận biết 2')
    qr_code = fields.Char(string='MÃ QR') 
    accessory_ids = fields.One2many('sgc.equipment.accessory', 'main_equipment_id', string='Phụ kiện liên kết')

    # ... (Các trường borrow_status, current_borrower_id... giữ nguyên) ...
    borrow_status = fields.Selection([
        ('available', 'Sẵn có'),
        ('borrowed', 'Đang mượn')
    ], string='Trạng thái Mượn', default='available', tracking=True, copy=False)
    current_borrower_id = fields.Many2one('res.users', string='Người đang mượn', tracking=True, readonly=True, copy=False)
    borrow_date = fields.Datetime(string='Thời gian mượn', tracking=True, readonly=True, copy=False)
    borrow_history_ids = fields.One2many('sgc.equipment.borrow.history', 'equipment_id', string='Lịch sử mượn/trả')

    # ... (Các hàm def action_borrow_equipment, action_return_equipment giữ nguyên) ...
    def action_borrow_equipment(self):
        self.ensure_one()
        if self.borrow_status == 'borrowed':
            raise UserError(_("Thiết bị này đang được mượn bởi %s.") % (self.current_borrower_id.name))
        self.write({
            'borrow_status': 'borrowed',
            'current_borrower_id': self.env.user.id,
            'borrow_date': fields.Datetime.now()
        })
        self.env['sgc.equipment.borrow.history'].create({
            'equipment_id': self.id,
            'borrower_id': self.env.user.id,
            'borrow_date': fields.Datetime.now(),
            'note': 'Thiết bị được mượn.',
            'company_id': self.company_id.id # Thêm company_id vào log
        })
        return True

    def action_return_equipment(self):
        self.ensure_one()
        if self.borrow_status == 'available':
            raise UserError(_("Thiết bị này đang ở trạng thái 'Sẵn có'."))
        history_log = self.env['sgc.equipment.borrow.history'].search([
            ('equipment_id', '=', self.id),
            ('borrower_id', '=', self.current_borrower_id.id),
            ('return_date', '=', False)
        ], limit=1, order='borrow_date desc')
        if history_log:
            history_log.write({
                'return_date': fields.Datetime.now(),
                'note': 'Thiết bị đã được trả.'
            })
        self.write({
            'borrow_status': 'available',
            'current_borrower_id': False,
            'borrow_date': False
        })
        return True
