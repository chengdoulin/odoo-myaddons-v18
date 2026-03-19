# Copyright 2019 Open Source Integrators
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo import _, api, models
from odoo.exceptions import ValidationError


class ResPartner(models.Model):
    _name = "res.partner"
    _inherit = ["res.partner", "tier.validation"]

    _tier_validation_buttons_xpath = "/form/header/field[@name='state']"
    _state_from = ["draft", "cancel"]
    _state_to = ["confirmed"]
    _cancel_state = ["inactive"]
    _tier_validation_manual_config = False

    def _get_under_validation_exceptions(self):
        """
        Override to allow all fields to be edited during validation.
        Only stage_id changes are restricted by permission checks in write method.
        """
        # Return all field names to make them editable during validation
        # This completely disables the form lock feature
        return list(self._fields.keys())
    
    def _check_allow_write_under_validation(self, vals):
        """
        Override to always allow writes during validation.
        Only stage_id is protected by permission checks in write method.
        """
        # Always return True to allow all writes
        return True
    
    def _check_allow_write_after_validation(self, vals):
        """
        Override to always allow writes after validation.
        Only stage_id is protected by permission checks in write method.
        """
        # Always return True to allow all writes
        return True
    
    def _get_tier_validation_readonly_domain(self):
        """
        Override to disable readonly domain.
        This prevents the form from being locked when review_ids exist.
        """
        # Return a domain that never matches (always False)
        return "False"

    def _add_tier_validation_reviews(self, node, params):
        """
        Override to prevent adding the reviews section to the form.
        This hides the approval records display while keeping all other functionality.
        """
        # Return an empty element instead of the reviews section
        from lxml import etree
        return etree.Element("div", style="display: none;")

    @api.model_create_multi
    def create(self, vals_list):
        """Override create to set initial stage to Draft."""
        # Set stage to Draft for new partners if not specified
        draft_stage = self.env.ref('partner_stage.partner_stage_draft', raise_if_not_found=False)
        if draft_stage:
            for vals in vals_list:
                if 'stage_id' not in vals:
                    vals['stage_id'] = draft_stage.id
                    vals['state'] = 'draft'
        
        partners = super().create(vals_list)
        
        # Don't auto-request validation - let user click "Request Validation" button
        # when they're ready
        
        return partners

    def _validate_tier(self, reviews=None):
        """Override to change stage to Active when validation is complete."""
        # Check required fields before validation
        active_stage = self.env.ref('partner_stage.partner_stage_active', raise_if_not_found=False)
        draft_stage = self.env.ref('partner_stage.partner_stage_draft', raise_if_not_found=False)
        
        if active_stage:
            for partner in self:
                # Check if all required fields for Active stage are filled
                missing_fields = partner._check_required_fields(active_stage.id)
                if missing_fields:
                    raise ValidationError(
                        _('Cannot approve partner "%s". The following required fields are missing:\n%s') 
                        % (partner.name, '\n'.join(['• ' + field for field in missing_fields]))
                    )
        
        res = super()._validate_tier(reviews)
        
        # When all tiers are validated, move to Active stage
        if active_stage and draft_stage:
            for partner in self:
                # Check if partner is validated and in Draft stage
                if partner.validated and partner.stage_id.id == draft_stage.id:
                    # Use context to skip permission check for automatic stage change
                    partner.with_context(skip_stage_permission_check=True).write({
                        'stage_id': active_stage.id,
                    })
        
        return res

    # Removed _partner_tier_revalidation_fields - we don't restrict field editing

    def write(self, vals):
        # Check permission before allowing stage_id changes
        if 'stage_id' in vals:
            # Allow if user has Partner Stage Manager permission or is superuser
            if not self.env.user.has_group('partner_stage.group_partner_stage_manager') and not self.env.su:
                # Check if this is an internal system call (from validation process)
                # by checking if we're in the context of tier validation
                if not self.env.context.get('skip_stage_permission_check'):
                    # Remove stage_id from vals to prevent unauthorized changes
                    vals = vals.copy()
                    del vals['stage_id']
        
        # Don't reset stage when revalidation fields change
        # Users can edit these fields freely without affecting the stage
        
        res = super().write(vals)
        
        # Invalidate cache to ensure related field (state) is updated
        if "stage_id" in vals:
            self.invalidate_recordset(['state'])
        
        # Don't restart validation when stage changes
        # if "stage_id" in vals and vals.get("stage_id") in self._state_from:
        #     self.restart_validation()
        
        return res
