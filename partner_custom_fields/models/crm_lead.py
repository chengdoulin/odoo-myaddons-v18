# -*- coding: utf-8 -*-
from odoo import models, fields


class CrmLead(models.Model):
    _inherit = 'crm.lead'

    # Related fields from partner to show in CRM Extra Information
    partner_email2 = fields.Char(
        string='Email2',
        related='partner_id.email2',
        readonly=False,
        store=True
    )
    
    partner_department_id = fields.Many2one(
        'partner.department',
        string='Department',
        related='partner_id.department_id',
        readonly=False,
        store=True
    )
    
    partner_existingbrand_ids = fields.Many2many(
        'product.brand',
        string='Existing Brand Serving',
        related='partner_id.existingbrand_ids',
        readonly=False
    )
