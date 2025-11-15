# -*- coding: utf-8 -*-
from odoo import models, fields, api, _ 
from odoo.exceptions import UserError 

class MaintenanceEquipment(models.Model):
    _inherit = 'maintenance.equipment'
    _description = 'Kế thừa Thiết bị (Sheet 5)'

    # Odoo đã có sẵn trường 'company_id' rồi, chúng ta sẽ dùng nó
    
    code = fields.Char(string='Mã Thiết Bị', required=True)
    department_id = fields.Many2one('hr.department', string='Mã phòng ban') 
    old_code = fields.Char(string='Mã thiết bị cũ')
    initial_cost = fields.Float(string='Chi phí ban đầu') 
    purchase_date = fields.Date(string='Ngày mua') 
    depreciation_rate = fields.Float(string='Tỷ lệ khấu hao (%)')
    fixed_location = fields.Char(string='Vị trí cố định')
    calibration_cert_file = fields.Many2one('ir.attachment', string='File chứng nhận hiệu chuẩn')
    image_1 = fields.Image(string='Ảnh nhận biết 1')
    image_2 = fields.Image(string='Ảnh nhận biết 2')
    
    accessory_ids = fields.One2many('sgc.equipment.accessory', 'main_equipment_id', string='Phụ kiện liên kết')

    # === CÁC TRƯỜNG MƯỢN/TRẢ ===
    borrow_status = fields.Selection([
        ('available', 'Sẵn có'),
        ('borrowed', 'Đang mượn')
    ], string='Trạng thái Mượn', default='available', tracking=True, copy=False)
    
    current_borrower_id = fields.Many2one(
        'res.users', 
        string='Người đang mượn', 
        tracking=True, 
        readonly=True, 
        copy=False
    )
    borrow_date = fields.Datetime(
        string='Thời gian mượn', 
        tracking=True, 
        readonly=True, 
        copy=False
    )
    
    borrow_history_ids = fields.One2many(
        'sgc.equipment.borrow.history', 
        'equipment_id', 
        string='Lịch sử mượn/trả'
    )
    
    # === TRƯỜNG QR CODE ===
    qr_code_data = fields.Char(string='Dữ liệu QR Code', copy=False, readonly=True)
    
    
    # === HÀM TẠO QR CODE ===
    def generate_qr_code_data(self):
        """
        Hàm này tạo ra một chuỗi URL duy nhất cho thiết bị
        """
        self.ensure_one()
        if not self.id:
            raise UserError(_("Bạn phải lưu thiết bị trước khi tạo mã QR."))
            
        base_url = self.env['ir.config_parameter'].sudo().get_param('web.base.url')
        # Cập nhật URL để trỏ đến App "Mượn trả thiết bị" nếu có thể
        # Ở đây chúng ta tạm trỏ đến form view chuẩn
        self.qr_code_data = f"{base_url}/web#id={self.id}&model={self._name}&view_type=form"

    # === HÀM MƯỢN/TRẢ (GỌI WIZARD) ===
    
    def action_borrow_equipment(self):
        """
        Hàm này mở Wizard (pop-up) để Mượn thiết bị.
        """
        self.ensure_one()
        return {
            'name': _('Mượn Thiết bị: %s') % self.name,
            'type': 'ir.actions.act_window',
            'res_model': 'sgc.equipment.action.wizard',
            'view_mode': 'form',
            'target': 'new', # 'new' = mở dạng pop-up
            'context': {
                'default_action_type': 'borrow',
                'default_equipment_id': self.id,
                'active_id': self.id, # Cần cho default_get của wizard
            }
        }

    def action_return_equipment(self):
        """
        Hàm này mở Wizard (pop-up) để Trả thiết bị.
        """
        self.ensure_one()
        return {
            'name': _('Trả Thiết bị: %s') % self.name,
            'type': 'ir.actions.act_window',
            'res_model': 'sgc.equipment.action.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_action_type': 'return',
                'default_equipment_id': self.id,
                'active_id': self.id, # Cần cho default_get của wizard
            }
        }