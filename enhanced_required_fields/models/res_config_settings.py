# -*- coding: utf-8 -*-
# Part of Enhanced Required Fields Module. See LICENSE file for full copyright and licensing details.

from odoo import api, fields, models
from odoo.exceptions import ValidationError


class ResConfigSettings(models.TransientModel):
    """
    Extends res.config.settings to add configuration options for the
    Enhanced Required Fields module.
    """
    _inherit = 'res.config.settings'

    enhanced_required_fields_enabled = fields.Boolean(
        string='Enable Required Field Enhancement',
        help='When enabled, visual indicators will be applied to all required fields across forms.',
        config_parameter='enhanced_required_fields.enabled',
        default=True,
    )

    required_field_style = fields.Selection(
        selection=[
            ('asterisk', 'Red Asterisk'),
            ('border', 'Border Highlight'),
            ('background', 'Background Highlight'),
        ],
        string='Visual Indicator Style',
        help='Choose the style of visual indicator for required fields.',
        config_parameter='enhanced_required_fields.style',
        default='asterisk',
    )

    excluded_models = fields.Char(
        string='Excluded Models',
        help='Comma-separated list of model names to exclude from required field enhancement (e.g., res.partner,product.product).',
        config_parameter='enhanced_required_fields.excluded_models',
        default='',
    )

    @api.model
    def get_values(self):
        """
        Retrieve configuration values from ir.config_parameter.
        
        Returns:
            dict: Configuration values including enabled state, style, and excluded models
        """
        res = super(ResConfigSettings, self).get_values()
        
        # Get configuration parameters
        IrConfigParameter = self.env['ir.config_parameter'].sudo()
        
        res.update(
            enhanced_required_fields_enabled=IrConfigParameter.get_param(
                'enhanced_required_fields.enabled', 
                default='True'
            ) == 'True',
            required_field_style=IrConfigParameter.get_param(
                'enhanced_required_fields.style', 
                default='asterisk'
            ),
            excluded_models=IrConfigParameter.get_param(
                'enhanced_required_fields.excluded_models', 
                default=''
            ),
        )
        
        return res

    def set_values(self):
        """
        Persist configuration values to ir.config_parameter.
        
        This method is called when the user saves the settings form.
        """
        super(ResConfigSettings, self).set_values()
        
        # Set configuration parameters
        IrConfigParameter = self.env['ir.config_parameter'].sudo()
        
        IrConfigParameter.set_param(
            'enhanced_required_fields.enabled',
            str(self.enhanced_required_fields_enabled)
        )
        IrConfigParameter.set_param(
            'enhanced_required_fields.style',
            self.required_field_style or 'asterisk'
        )
        IrConfigParameter.set_param(
            'enhanced_required_fields.excluded_models',
            self.excluded_models or ''
        )

    @api.constrains('excluded_models')
    def _validate_excluded_models(self):
        """
        Validate that all model names in the excluded_models field exist in the system.
        
        This constraint is triggered when the excluded_models field is modified.
        It checks each model name against the ir.model records to ensure they are valid.
        
        Raises:
            ValidationError: If any model name in the list does not exist in the system,
                           with specific details about which model names are invalid.
        """
        for record in self:
            if not record.excluded_models:
                # Empty string is valid - no models to exclude
                continue
            
            # Parse the comma-separated list of model names
            model_names = [name.strip() for name in record.excluded_models.split(',') if name.strip()]
            
            if not model_names:
                # Only whitespace/commas, treat as empty
                continue
            
            # Check each model name against ir.model
            IrModel = self.env['ir.model'].sudo()
            invalid_models = []
            
            for model_name in model_names:
                # Search for the model in ir.model
                model_exists = IrModel.search([('model', '=', model_name)], limit=1)
                
                if not model_exists:
                    invalid_models.append(model_name)
            
            # Raise validation error if any invalid models were found
            if invalid_models:
                raise ValidationError(
                    "The following model names are invalid and do not exist in the system: %s. "
                    "Please ensure all model names are correct (e.g., res.partner, product.product)."
                    % ', '.join(invalid_models)
                )
