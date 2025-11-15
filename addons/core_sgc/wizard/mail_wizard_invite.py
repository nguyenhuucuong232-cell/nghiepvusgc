# -*- coding: utf-8 -*-
from odoo import api, fields, models, _

# The original implementation inherits mail.wizard.invite which may not
# be available at import time during module migration/installation.
# To avoid registry load errors, only declare the extension when the
# original mail wizard module is importable.
try:
    # Try to import the original mail wizard python module. If it's
    # available on the addons path this will succeed and we can safely
    # inherit the transient model.
    import importlib
    importlib.import_module('odoo.addons.mail.wizard.mail_wizard_invite')
    _MAIL_INVITE_AVAILABLE = True
except Exception:
    _MAIL_INVITE_AVAILABLE = False

if _MAIL_INVITE_AVAILABLE:
    class Invite(models.TransientModel):
        _inherit = 'mail.wizard.invite'
        _description = 'Invite wizard'

        partner_ids = fields.Many2many(domain=[])
else:
    # Fallback: define nothing. If mail.wizard.invite truly doesn't exist
    # in the current environment, it's better for the module to skip this
    # small extension than to fail the whole registry build. If you need
    # this field and the invite wizard, ensure the 'mail' addon providing
    # it is present and add it to the module dependencies.
    pass