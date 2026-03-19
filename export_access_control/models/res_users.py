# -*- coding: utf-8 -*-
from odoo import models, api

class ResUsers(models.Model):
    _inherit = 'res.users'

    @api.model
    def fetch_export_models(self):
        """Override base_export_manager's fetch_export_models method to consider model-wise export permissions."""
        self = self.sudo()
        
        # Get all groups the user belongs to
        user_groups = self.env.user.groups_id
        
        # Get all export access controls for the user's groups
        access_controls = self.env['export.access.control'].sudo().search([
            ('group_id', 'in', user_groups.ids)
        ])
        
        # Build model-wise export permissions dictionary
        model_export_permissions = {}
        for control in access_controls:
            model_export_permissions[control.model_id.model] = {
                'allow_export': control.allow_export,
                'require_audit': control.require_audit
            }
        
        # Get all models where the user has export access
        export_models = []
        for model in self.env['ir.model'].sudo().search([]):
            # Check if there's a specific access control for this model
            if model.model in model_export_permissions:
                if model_export_permissions[model.model]['allow_export']:
                    export_models.append(model.model)
            # If no specific access control, do not allow export by default
            # This ensures that only models with explicit allow_export=True are allowed
        
        return export_models
    
    @api.model
    def check_export_access(self, model_name):
        """Check if the current user has export access for the given model."""
        self = self.sudo()
        model = self.env['ir.model'].sudo().search([('model', '=', model_name)], limit=1)
        if not model:
            return False
        
        # Get all groups the user belongs to
        user_groups = self.env.user.groups_id
        
        # Check if there's any export access control record for this model and user's groups
        access_control = self.env['export.access.control'].sudo().search([
            ('model_id', '=', model.id),
            ('group_id', 'in', user_groups.ids)
        ], limit=1)
        
        if access_control:
            return access_control.allow_export
        
        # If no specific access control, return True by default
        return True
    
    def log_export_audit(self, model_name, record_count, export_format='csv', description=''):
        """Log an export operation in the audit log."""
        self = self.sudo()
        model = self.env['ir.model'].sudo().search([('model', '=', model_name)], limit=1)
        if not model:
            return
        
        # Get all groups the user belongs to
        user_groups = self.env.user.groups_id
        
        # Check if any access control for this model and user's groups requires audit
        access_control = self.env['export.access.control'].sudo().search([
            ('model_id', '=', model.id),
            ('group_id', 'in', user_groups.ids),
            ('require_audit', '=', True)
        ], limit=1)
        
        if access_control:
            self.env['export.audit.log'].sudo().create({
                'user_id': self.env.user.id,
                'model_id': model.id,
                'record_count': record_count,
                'export_format': export_format,
                'description': description
            })
