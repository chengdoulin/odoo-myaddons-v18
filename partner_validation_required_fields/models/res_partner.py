# -*- coding: utf-8 -*-
# Copyright 2024 Kian
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).

from odoo import _, api, models
from odoo.exceptions import ValidationError


class ResPartner(models.Model):
    _inherit = "res.partner"

    def request_validation(self):
        """
        Override request_validation to check required fields before submitting for approval.
        
        This method validates that all required fields for the target stage (Active) are filled
        before allowing the validation request to proceed. This reduces communication overhead
        between sales/purchase teams and finance teams.
        """
        # Get the target stage (Active stage where partners will be moved after validation)
        active_stage = self.env.ref('partner_stage.partner_stage_active', raise_if_not_found=False)
        
        if not active_stage:
            # If no active stage is configured, proceed with normal validation
            return super().request_validation()
        
        # Check required fields for each partner
        for partner in self:
            missing_fields = partner._check_required_fields(active_stage.id)
            
            if missing_fields:
                # Create a user-friendly error message
                partner_type_info = []
                if partner.is_customer:
                    partner_type_info.append("Customer")
                if partner.is_vendor:
                    partner_type_info.append("Vendor")
                
                partner_type_str = ", ".join(partner_type_info) if partner_type_info else "Partner"
                
                error_message = _(
                    'Cannot submit validation request!\n\n'
                    'Partner "%s" (%s) is missing the following required fields:\n\n%s\n\n'
                    'Please complete these fields before clicking "Request Validation".'
                ) % (
                    partner.name or _('New Partner'),
                    partner_type_str,
                    '\n'.join(['• ' + field for field in missing_fields])
                )
                
                raise ValidationError(error_message)
        
        # If all required fields are filled, proceed with normal validation request
        return super().request_validation()

    def _get_validation_target_stage(self):
        """
        Get the target stage that partners will be moved to after validation.
        This is typically the 'Active' stage.
        
        Returns:
            res.partner.stage: The target stage record, or False if not found
        """
        return self.env.ref('partner_stage.partner_stage_active', raise_if_not_found=False)

    def _check_validation_requirements(self):
        """
        Check if partner meets all requirements for validation request.
        This method can be extended by other modules to add additional checks.
        
        Returns:
            tuple: (is_valid, error_message)
                is_valid (bool): True if partner can request validation
                error_message (str): Error message if validation fails
        """
        target_stage = self._get_validation_target_stage()
        
        if not target_stage:
            return True, ""
        
        missing_fields = self._check_required_fields(target_stage.id)
        
        if missing_fields:
            partner_type_info = []
            if self.is_customer:
                partner_type_info.append("Customer")
            if self.is_vendor:
                partner_type_info.append("Vendor")
            
            partner_type_str = ", ".join(partner_type_info) if partner_type_info else "Partner"
            
            error_message = _(
                'Cannot submit validation request!\n\n'
                'Partner "%s" (%s) is missing the following required fields:\n\n%s\n\n'
                'Please complete these fields before clicking "Request Validation".'
            ) % (
                self.name or _('New Partner'),
                partner_type_str,
                '\n'.join(['• ' + field for field in missing_fields])
            )
            
            return False, error_message
        
        return True, ""

    @api.model
    def get_validation_help_message(self):
        """
        Get a help message explaining the validation requirements.
        This can be used in UI to guide users.
        
        Returns:
            str: Help message for users
        """
        return _(
            "Before submitting for validation, please ensure:\n"
            "• All required fields are completed\n"
            "• Customer information includes customer-specific required fields\n"
            "• Vendor information includes vendor-specific required fields\n"
            "• Company-type partners have at least one contact person\n\n"
            "Complete information helps avoid repeated communication during financial review."
        )