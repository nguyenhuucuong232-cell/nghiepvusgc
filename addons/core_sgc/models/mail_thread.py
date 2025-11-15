# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.

import ast
import base64
import datetime
import dateutil
import email
import email.policy
import hashlib
import hmac
import json
import lxml
import logging
import pytz
import re
import time
import threading

from collections import namedtuple
from email.message import EmailMessage
from email import message_from_string
from lxml import etree
from werkzeug import urls
from xmlrpc import client as xmlrpclib
from markupsafe import Markup

from odoo import _, api, exceptions, fields, models, tools, SUPERUSER_ID
from odoo.exceptions import MissingError, AccessError
from odoo.osv import expression
from odoo.tools import is_html_empty
from odoo.tools.misc import clean_context, split_every

_logger = logging.getLogger(__name__)


class MailThread(models.AbstractModel):
    _inherit = 'mail.thread'

    def message_subscribe(self, partner_ids=None, subtype_ids=None):
        if not self or not partner_ids:
            return True
        if set(self.env['res.partner'].browse(partner_ids).mapped("type")) <= {"private"}:
            partner_ids = partner_ids or []
            adding_current = set(partner_ids) == set([self.env.user.partner_id.id])
            customer_ids = [] if adding_current else None

            if partner_ids and adding_current:
                try:
                    self.check_access_rights('read')
                    self.check_access_rule('read')
                except exceptions.AccessError:
                    return False
            else:
                self.check_access_rights('write')
                self.check_access_rule('write')

            # filter inactive and private addresses
            if partner_ids and not adding_current:
                partner_ids = self.env['res.partner'].sudo().search(
                    [('id', 'in', partner_ids), ('active', '=', True)]).ids

            return self._message_subscribe(partner_ids, subtype_ids, customer_ids=customer_ids)
        return super(MailThread, self).message_subscribe(partner_ids, subtype_ids)
