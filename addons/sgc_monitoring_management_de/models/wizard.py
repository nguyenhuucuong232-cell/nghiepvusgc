# -*- coding: utf-8 -*-
from odoo import models, fields, api, _


class SgcEquipmentActionWizard(models.TransientModel):
    _name = 'sgc.equipment.action.wizard'
    _description = 'Wizard to borrow / return equipment'

    action_type = fields.Selection([
        ('borrow', 'Borrow'),
        ('return', 'Return')
    ], string='Action Type', required=True, default='borrow')
    equipment_id = fields.Many2one('maintenance.equipment', string='Equipment', required=True)
    borrower_id = fields.Many2one('res.users', string='Borrower', default=lambda self: self.env.uid)
    borrow_note = fields.Text(string='Borrow Note')
    return_note = fields.Text(string='Return Note')

    def action_confirm(self):
        """Perform the borrow or return action and record history."""
        self.ensure_one()
        Equipment = self.env['maintenance.equipment']
        History = self.env['sgc.equipment.borrow.history']
        if self.action_type == 'borrow':
            # mark equipment as borrowed
            self.equipment_id.write({
                'borrow_status': 'borrowed',
                'current_borrower_id': self.borrower_id.id,
                'borrow_date': fields.Datetime.now(),
            })
            History.create({
                'equipment_id': self.equipment_id.id,
                'borrower_id': self.borrower_id.id,
                'borrow_date': fields.Datetime.now(),
                'borrow_note': self.borrow_note,
            })
        else:
            # mark equipment as returned
            self.equipment_id.write({
                'borrow_status': 'available',
                'current_borrower_id': False,
            })
            History.create({
                'equipment_id': self.equipment_id.id,
                'borrower_id': self.borrower_id.id,
                'return_date': fields.Datetime.now(),
                'return_note': self.return_note,
            })
        return {'type': 'ir.actions.act_window_close'}
