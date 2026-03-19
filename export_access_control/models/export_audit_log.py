# -*- coding: utf-8 -*-
from odoo import fields, models

class ExportAuditLog(models.Model):
    _name = 'export.audit.log'
    _description = 'Export Audit Log'
    _order = 'export_date desc'
    _rec_name = 'export_date'
    
    active = fields.Boolean(
        string='Active',
        default=True,
        help='If unchecked, it will allow you to hide the audit log without removing it.'
    )

    user_id = fields.Many2one(
        'res.users',
        string='User',
        required=True,
        ondelete='cascade',
        default=lambda self: self.env.user
    )
    model_id = fields.Many2one(
        'ir.model',
        string='Model',
        required=True,
        ondelete='cascade'
    )
    model_name = fields.Char(
        string='Model Name',
        related='model_id.model',
        store=True
    )
    export_date = fields.Datetime(
        string='Export Date',
        required=True,
        default=fields.Datetime.now
    )
    record_count = fields.Integer(
        string='Record Count',
        required=True,
        help='Number of records exported'
    )
    export_format = fields.Selection(
        [
            ('csv', 'CSV'),
            ('excel', 'Excel'),
            ('pdf', 'PDF'),
            ('other', 'Other')
        ],
        string='Export Format',
        required=True
    )
    description = fields.Text(
        string='Description',
        help='Additional information about the export operation'
    )
    
    def action_archive(self):
        """Archive selected audit logs."""
        return self.write({'active': False})
    
    def action_unarchive(self):
        """Unarchive selected audit logs."""
        return self.write({'active': True})
    
    def action_delete(self):
        """Delete selected audit logs."""
        return self.unlink()
