# -*- coding: utf-8 -*-
from odoo import fields, models, api

class ExportAccessControl(models.Model):
    _name = 'export.access.control'
    _description = 'Export Access Control'
    _rec_name = 'model_id'

    model_id = fields.Many2one(
        'ir.model',
        string='Model',
        required=True,
        ondelete='cascade',
        help='Select the model to control export access'
    )
    group_id = fields.Many2one(
        'res.groups',
        string='Group',
        required=True,
        ondelete='cascade',
        help='Select the group to apply export restrictions'
    )
    allow_export = fields.Boolean(
        string='Allow Export',
        default=True,
        help='Allow users in this group to export data from this model'
    )
    require_audit = fields.Boolean(
        string='Require Audit',
        default=True,
        help='Create an audit log when users in this group export data from this model'
    )

    _sql_constraints = [
        ('unique_model_group', 'unique(model_id, group_id)', 'There can be only one export access control record per model and group!'),
    ]
