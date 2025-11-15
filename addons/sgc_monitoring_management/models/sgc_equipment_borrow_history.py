# -*- coding: utf-8 -*-
from odoo import models, fields

class SgcEquipmentBorrowHistory(models.Model):
    _name = 'sgc.equipment.borrow.history'
    _description = 'Lịch sử Mượn/Trả Thiết bị'
    _order = 'borrow_date desc'

    equipment_id = fields.Many2one(
        'maintenance.equipment', 
        string='Thiết bị', 
        ondelete='cascade', 
        required=True
    )
    # === THÊM VÀO Ở ĐÂY ===
    company_id = fields.Many2one(
        'res.company', 
        related='equipment_id.company_id', 
        store=True, 
        string='Công ty'
    )
    # === KẾT THÚC THÊM VÀO ===
    
    borrower_id = fields.Many2one('res.users', string='Người mượn', required=True)
    borrow_date = fields.Datetime(string='Ngày mượn', required=True, default=fields.Datetime.now)
    return_date = fields.Datetime(string='Ngày trả')
    note = fields.Text(string='Ghi chú')
