# -*- coding: utf-8 -*-
from odoo import models, fields, api, _
from odoo.exceptions import UserError

class SgcEquipmentActionWizard(models.TransientModel):
    _name = 'sgc.equipment.action.wizard'
    _description = 'Wizard Mượn/Trả Thiết bị'

    # Trường này xác định wizard đang dùng cho Mượn hay Trả
    action_type = fields.Selection([
        ('borrow', 'Mượn'),
        ('return', 'Trả')
    ], string='Hành động', readonly=True)
    
    equipment_id = fields.Many2one(
        'maintenance.equipment', 
        string='Thiết bị', 
        readonly=True
    )
    
    # === TRƯỜNG "NOTE" BỊ THIẾU LÀ ĐÂY ===
    note = fields.Text(string='Ghi chú')
    # === KẾT THÚC ===
    
    image_1 = fields.Image(string='Ảnh Tình trạng 1')
    image_2 = fields.Image(string='Ảnh Tình trạng 2')
    
    @api.model
    def default_get(self, fields):
        res = super(SgcEquipmentActionWizard, self).default_get(fields)
        # Lấy thông tin từ context mà nút bấm đã gửi qua
        res['equipment_id'] = self.env.context.get('active_id')
        res['action_type'] = self.env.context.get('default_action_type')
        return res

    def confirm_action(self):
        """Hàm chính để xử lý Mượn hoặc Trả."""
        self.ensure_one()
        
        if self.action_type == 'borrow':
            # --- XỬ LÝ MƯỢN ---
            if self.equipment_id.borrow_status == 'borrowed':
                raise UserError(_("Thiết bị này đang được mượn bởi %s.") % (self.equipment_id.current_borrower_id.name))
            
            # 1. Cập nhật thiết bị
            self.equipment_id.write({
                'borrow_status': 'borrowed',
                'current_borrower_id': self.env.user.id,
                'borrow_date': fields.Datetime.now()
            })
            
            # 2. Tạo log lịch sử với Ghi chú và Hình ảnh
            self.env['sgc.equipment.borrow.history'].create({
                'equipment_id': self.equipment_id.id,
                'borrower_id': self.env.user.id,
                'borrow_date': fields.Datetime.now(),
                'borrow_note': self.note,
                'image_borrow_1': self.image_1,
                'image_borrow_2': self.image_2,
                'company_id': self.equipment_id.company_id.id
            })
            
        elif self.action_type == 'return':
            # --- XỬ LÝ TRẢ ---
            if self.equipment_id.borrow_status == 'available':
                raise UserError(_("Thiết bị này đang ở trạng thái 'Sẵn có'."))

            # 1. Tìm log lịch sử gần nhất chưa trả
            history_log = self.env['sgc.equipment.borrow.history'].search([
                ('equipment_id', '=', self.equipment_id.id),
                ('return_date', '=', False)
            ], limit=1, order='borrow_date desc')
            
            # 2. Cập nhật log với thông tin Trả
            if history_log:
                history_log.write({
                    'return_date': fields.Datetime.now(),
                    'return_note': self.note,
                    'image_return_1': self.image_1,
                    'image_return_2': self.image_2,
                })
            
            # 3. Cập nhật thiết bị về 'Sẵn có'
            self.equipment_id.write({
                'borrow_status': 'available',
                'current_borrower_id': False,
                'borrow_date': False
            })
            
        return {'type': 'ir.actions.act_window_close'}