# -*- coding: utf-8 -*-

from odoo import models, fields


class ResCompany(models.Model):
    """
    Extend res.company to configure which sync bot user is assigned to each company.

    Design:
    - Each company on the Hub server can designate a dedicated sync bot user
    - The Spoke server passes hub_company_id in its sync config
    - The sync bot authenticates and queries are filtered by company via
      Odoo's built-in multi-company rules (allowed_company_ids context)
    - This allows a single CRM Sync Bot user OR per-company bot users,
      both approaches work transparently
    """

    _inherit = 'res.company'

    crm_sync_bot_user_id = fields.Many2one(
        'res.users',
        string='CRM Sync Bot User',
        help=(
            'The sync bot user designated for this company. '
            'Spoke servers that want to sync this company\'s customers '
            'should use this user\'s credentials in their sync configuration.'
        ),
        domain=[('active', '=', True)],
    )
