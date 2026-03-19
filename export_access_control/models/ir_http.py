# -*- coding: utf-8 -*-
from odoo import models
from odoo.http import request

class Http(models.AbstractModel):
    _inherit = 'ir.http'

    def session_info(self):
        """Extend session_info to include model-wise export permissions."""
        res = super().session_info()
        user = request.env.user
        
        # Get all export access controls for the user's groups
        user_groups = user.groups_id
        access_controls = request.env['export.access.control'].sudo().search([
            ('group_id', 'in', user_groups.ids)
        ])
        
        # Build model-wise export permissions dictionary
        model_export_permissions = {}
        for control in access_controls:
            model_export_permissions[control.model_id.model] = {
                'allow_export': control.allow_export,
                'require_audit': control.require_audit
            }
        
        res.update({
            'model_export_permissions': model_export_permissions
        })
        return res
