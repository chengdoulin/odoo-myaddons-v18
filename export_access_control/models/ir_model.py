# -*- coding: utf-8 -*-
from odoo import fields, models, api

class IrModel(models.Model):
    _inherit = 'ir.model'

    export_access_control_ids = fields.One2many(
        'export.access.control',
        'model_id',
        string='Export Access Controls',
        help='Export access controls for this model'
    )
    
    def action_open_export_access_control(self):
        """Open the export access control list for this model."""
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Export Access Controls',
            'res_model': 'export.access.control',
            'view_mode': 'tree,form',
            'domain': [('model_id', '=', self.id)],
            'context': {'default_model_id': self.id},
        }
