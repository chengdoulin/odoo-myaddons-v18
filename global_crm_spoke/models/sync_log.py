# -*- coding: utf-8 -*-

from odoo import models, fields


class SyncLog(models.Model):
    """
    Records each partner sync operation for audit and troubleshooting.
    One record per partner per sync run.
    """
    _name = 'sync.log'
    _description = 'CRM Sync Log'
    _order = 'sync_date desc, id desc'
    _rec_name = 'partner_name'

    config_id = fields.Many2one(
        'sync.central.config',
        string='Sync Config',
        ondelete='set null',
        index=True,
    )
    sync_date = fields.Datetime(
        string='Sync Time',
        required=True,
        default=fields.Datetime.now,
        index=True,
    )
    partner_id = fields.Many2one(
        'res.partner',
        string='Partner',
        ondelete='set null',
        index=True,
    )
    partner_name = fields.Char(
        string='Partner Name',
        required=True,
    )
    hub_partner_id = fields.Integer(
        string='Hub Partner ID',
        help='Record ID on the Hub server',
    )
    operation = fields.Selection([
        ('created', 'Created'),
        ('updated', 'Updated'),
        ('error',   'Error'),
    ], string='Operation', required=True, index=True)

    error_message = fields.Text(
        string='Error Message',
    )
    is_company = fields.Boolean(
        string='Is Company',
    )
    company_id = fields.Many2one(
        'res.company',
        string='Company',
        help='The Odoo company this partner belongs to',
    )
