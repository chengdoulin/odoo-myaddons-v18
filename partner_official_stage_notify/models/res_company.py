# -*- coding: utf-8 -*-

from odoo import models, fields


class ResCompany(models.Model):
    """Extend res.company to add finance notification contacts and required fields configuration."""
    
    _inherit = 'res.company'

    finance_notification_partner_ids = fields.Many2many(
        'res.partner',
        'company_finance_notification_partner_rel',
        'company_id',
        'partner_id',
        string='Finance Notification Contacts',
        help='Finance team members who will receive notifications when customers become official'
    )
    
    partner_official_required_field_ids = fields.Many2many(
        'ir.model.fields',
        'company_partner_official_required_field_rel',
        'company_id',
        'field_id',
        string='Required Fields for Official Cooperation',
        domain=[('model', '=', 'res.partner')],
        help='Fields that must be filled before a partner can be set as official cooperation'
    )
