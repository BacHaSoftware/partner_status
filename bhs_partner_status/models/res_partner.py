# -*- coding: utf-8 -*-

from datetime import timedelta
from odoo import models, fields, api, _
from odoo.exceptions import ValidationError
from odoo.tools.safe_eval import safe_eval


class ResPartner(models.Model):

    _inherit = 'res.partner'

    status = fields.Selection([
        ('active', 'Active'),
        ('inactive', 'Inactive'),
        ('dead', 'Dead'),
        ('never_touch', 'Never Touch'),
        ('archived', 'Archived')],
        string='Customer Status', default='active')


    def write(self, vals):
        status = vals.get('status')
        if status:
            for rec in self:
                email = vals.get('email', rec.email)
                if not email:
                    continue
                blacklist = self.env['mail.blacklist'].sudo()
                if status in ('dead', 'never_touch'):
                    blacklist._add(email)
                else:
                    blacklist._remove(email)
        return super().write(vals)
