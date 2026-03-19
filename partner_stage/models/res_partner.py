# Copyright 2021 Open Source Integrators
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, ValidationError
from lxml import etree


class Partner(models.Model):
    _inherit = "res.partner"

    @api.model
    def _get_default_stage_id(self):
        return self.env["res.partner.stage"].search(
            [("is_default", "=", True)], limit=1
        )

    @api.model
    def _read_group_stage_id(self, states, domain):
        return states.search([])

    @api.model
    def _get_default_is_customer(self):
        """
        Auto-check 'is_customer' when creating partner from:
        - CRM (crm.lead)
        - Sale Order (sale.order)
        - Sales menu
        """
        # Check context for default values or active model
        ctx = self.env.context
        
        # Check if coming from CRM
        if ctx.get('default_is_customer') or ctx.get('search_default_customer'):
            return True
        
        # Check active model in context
        active_model = ctx.get('active_model', '')
        if active_model in ['crm.lead', 'sale.order']:
            return True
        
        # Check if there's a parent CRM lead or sale order
        if ctx.get('default_opportunity_id') or ctx.get('default_lead_id'):
            return True
        
        return False

    def _should_enable_restricted_access(self):
        """
        Check if 'is_restricted' should be enabled for this partner based on context.
        This is called during save (write/create) instead of as a default value.
        
        Returns True if partner is created from:
        - CRM (crm.lead)
        - Sale Order (sale.order)
        - Sales menu
        
        This integrates with customer_access_control module if installed.
        """
        # Only check if customer_access_control module is installed
        if 'is_restricted' not in self._fields:
            return False
        
        # Check context for default values or active model
        ctx = self.env.context
        
        # Check if coming from CRM or Sales
        if ctx.get('default_is_customer') or ctx.get('search_default_customer'):
            return True
        
        # Check active model in context
        active_model = ctx.get('active_model', '')
        if active_model in ['crm.lead', 'sale.order']:
            return True
        
        # Check if there's a parent CRM lead or sale order
        if ctx.get('default_opportunity_id') or ctx.get('default_lead_id'):
            return True
        
        return False

    @api.model
    def _get_default_is_vendor(self):
        """
        Auto-check 'is_vendor' when creating partner from:
        - Purchase Order (purchase.order)
        - Purchase menu
        """
        # Check context for default values
        ctx = self.env.context
        
        # Check if coming from Purchase
        if ctx.get('default_is_vendor') or ctx.get('search_default_supplier'):
            return True
        
        # Check active model in context
        active_model = ctx.get('active_model', '')
        if active_model == 'purchase.order':
            return True
        
        # Check if there's a parent purchase order
        if ctx.get('default_purchase_id'):
            return True
        
        return False

    def _check_required_fields(self, stage_id):
        """
        Check if all required fields for the given stage are filled.
        Returns a list of missing field labels.
        Considers partner type (customer/vendor) for specific required fields.
        """
        if not stage_id:
            return []
        
        stage = self.env['res.partner.stage'].browse(stage_id)
        missing_fields = []
        
        for partner in self:
            # Collect all required fields for this partner
            required_fields = stage.required_field_ids  # Common fields for all
            
            # Add customer-specific required fields
            if partner.is_customer:
                required_fields |= stage.customer_required_field_ids
            
            # Add vendor-specific required fields
            if partner.is_vendor:
                required_fields |= stage.vendor_required_field_ids
            
            # Check each required field
            for required_field in required_fields:
                field_name = required_field.field_name
                if field_name in self._fields:
                    value = partner[field_name]
                    # Check if field is empty
                    if not value:
                        # Add field label with type indicator if it's type-specific
                        if required_field in stage.customer_required_field_ids and not required_field in stage.required_field_ids:
                            missing_fields.append(f"{required_field.name} (Customer)")
                        elif required_field in stage.vendor_required_field_ids and not required_field in stage.required_field_ids:
                            missing_fields.append(f"{required_field.name} (Vendor)")
                        else:
                            missing_fields.append(required_field.name)
        
        # Remove duplicates while preserving order
        seen = set()
        unique_missing = []
        for field in missing_fields:
            if field not in seen:
                seen.add(field)
                unique_missing.append(field)
        
        return unique_missing


    def _check_company_has_child_contacts(self):
        """
        验证公司联系人是否至少有一个子联系人
        需求：
        - 只验证主联系人（parent_id 为空）
        - 只验证公司类型（is_company = True）
        - 只验证客户（is_customer = True）
        - 子联系人不受此限制
        - 如果用户只能创建公司联系人，则豁免此要求
        """
        user = self.env.user
        
        # 检查用户权限 - 如果用户只能创建公司联系人，则豁免子联系人要求
        # 因为这类用户无法创建个人类型的子联系人
        is_company_only = user.has_group('partner_stage.group_company_contact_only')
        if is_company_only:
            return
        
        for partner in self:
            # 跳过子联系人和地址
            if partner.parent_id:
                continue
            
            # 只验证公司类型
            if not partner.is_company:
                continue
            
            # 只验证客户 - 跳过非客户（如Odoo多公司等）
            if not partner.is_customer:
                continue
            
            # 检查是否有子联系人
            if not partner.child_ids:
                raise ValidationError(
                    _("Company contact '%s' must have at least one child contact. "
                      "Please add at least one contact person in the 'Contacts & Addresses' tab before saving.") 
                    % partner.name
                )

    def _check_contact_type_permission(self, vals):
        """
        检查用户是否有权限创建/修改联系人类型
        需求：
        - 如果用户只能创建公司联系人，则不允许创建个人联系人
        - 子联系人不受此限制（可以创建个人类型的子联系人）
        - 没有特殊权限的用户可以创建任何类型的联系人
        """
        # 跳过系统操作
        if self.env.su or self.env.context.get('install_mode'):
            return
        
        # 跳过子联系人（子联系人不受限制）
        if vals.get('parent_id') or self.env.context.get('default_parent_id'):
            return
        
        # 跳过地址类型
        if vals.get('type') in ['contact', 'invoice', 'delivery', 'other']:
            return
        
        user = self.env.user
        
        # 检查用户是否只能创建公司联系人
        is_company_only = user.has_group('partner_stage.group_company_contact_only')
        
        # 只有当用户被明确设置为"Company Contact Only"时才进行限制
        if is_company_only:
            # 确定联系人类型
            is_company = vals.get('is_company')
            if is_company is None and 'company_type' in vals:
                is_company = (vals['company_type'] == 'company')
            elif is_company is None and self:
                is_company = self.is_company
            elif is_company is None:
                # 对于新记录，如果没有明确指定类型，使用系统默认值（通常是个人）
                try:
                    defaults = self.default_get(['is_company'])
                    is_company = defaults.get('is_company', False)
                except Exception:
                    # 如果获取默认值失败，假设为个人联系人
                    is_company = False
            
            # 如果尝试创建个人联系人，抛出错误
            if not is_company:
                raise AccessError(
                    _("You only have permission to create company contacts. "
                      "Please set the contact type to 'Company' or contact your administrator.")
                )
        
        # 对于没有特殊权限的用户，不进行任何限制

    def write(self, vals):
        """Check permission before allowing stage_id changes and validate required fields"""
        
        # Check contact type permission
        self._check_contact_type_permission(vals)
        
        # Check if stage is being changed
        if 'stage_id' in vals:
            # Check if user has Partner Stage Manager permission
            if not self.env.user.has_group('partner_stage.group_partner_stage_manager'):
                # Remove stage_id from vals to prevent unauthorized changes
                vals = vals.copy()
                del vals['stage_id']
            else:
                # Check required fields for the new stage
                missing_fields = self._check_required_fields(vals['stage_id'])
                if missing_fields:
                    raise ValidationError(
                        _('Cannot change to this stage. The following required fields are missing:\n%s') 
                        % '\n'.join(['• ' + field for field in missing_fields])
                    )
        
        # After write, check if current stage has required fields that are now missing
        result = super().write(vals)
        
        # Only validate if we're not in a special context (like tier validation)
        if not self.env.context.get('skip_required_field_check'):
            for partner in self:
                if partner.stage_id:
                    # Check if any of the updated fields are required fields for current stage
                    stage_required_field_names = partner.stage_id.required_field_ids.mapped('field_name')
                    updated_required_fields = set(vals.keys()) & set(stage_required_field_names)
                    
                    # If we updated a required field, or if we're creating/updating important fields
                    if updated_required_fields or any(key in vals for key in ['name', 'email', 'phone', 'country_id']):
                        missing_fields = partner._check_required_fields(partner.stage_id.id)
                        if missing_fields:
                            raise ValidationError(
                                _('Cannot save. The current stage "%s" requires the following fields:\n%s') 
                                % (partner.stage_id.name, '\n'.join(['• ' + field for field in missing_fields]))
                            )
        
        return result

    stage_id = fields.Many2one(
        comodel_name="res.partner.stage",
        group_expand="_read_group_stage_id",
        default=_get_default_stage_id,
        copy=False,
        index=True,
        tracking=True,
        string="Stage",
    )
    state = fields.Selection(
        related="stage_id.state",
        store=True,
        readonly=True,
        string="State",
    )
    
    # Customer and Vendor identification fields
    is_customer = fields.Boolean(
        string="Is a Customer",
        help="Check this box if this contact is a customer",
        tracking=True,
        default=_get_default_is_customer,
    )
    is_vendor = fields.Boolean(
        string="Is a Vendor",
        help="Check this box if this contact is a vendor/supplier",
        tracking=True,
        default=_get_default_is_vendor,
    )
    
    # UI control field for Company Contact Only permission
    user_has_company_only_permission = fields.Boolean(
        string="User Has Company Only Permission",
        compute="_compute_user_has_company_only_permission",
        help="Technical field to control UI visibility based on user permissions"
    )


    @api.depends_context('uid')
    def _compute_user_has_company_only_permission(self):
        """Compute if current user has Company Contact Only permission"""
        user = self.env.user
        is_company_only = user.has_group('partner_stage.group_company_contact_only')
        for partner in self:
            partner.user_has_company_only_permission = is_company_only

    @api.model
    def default_get(self, fields_list):
        """Set default contact type for company-only users"""
        defaults = super(Partner, self).default_get(fields_list)
        
        user = self.env.user
        is_company_only = user.has_group('partner_stage.group_company_contact_only')
        
        # 如果用户只能创建公司联系人，且不是创建子联系人，设置默认值
        if is_company_only and not self.env.context.get('default_parent_id'):
            if 'is_company' in fields_list:
                defaults['is_company'] = True
            if 'company_type' in fields_list:
                defaults['company_type'] = 'company'
        
        return defaults

    @api.model_create_multi
    def create(self, vals_list):
        """Override create to auto-enable is_restricted and validate company contacts"""
        # Process each record
        for vals in vals_list:
            # Check contact type permission
            self._check_contact_type_permission(vals)
            
            # Only auto-set is_restricted if not explicitly provided and field exists
            if 'is_restricted' not in vals and 'is_restricted' in self._fields:
                # Create a temporary record to check context
                if self._should_enable_restricted_access():
                    vals['is_restricted'] = True
        
        # Create partners
        partners = super().create(vals_list)
        
        # Validate company contacts must have child contacts
        if not self.env.context.get('skip_child_contact_check'):
            for partner in partners:
                partner._check_company_has_child_contacts()
        
        return partners

    def action_set_stage_draft(self):
        """Set partner stage to Draft"""
        draft_stage = self.env.ref('partner_stage.partner_stage_draft', raise_if_not_found=False)
        if draft_stage:
            # Use context to skip permission check since this action itself requires permission
            # Update both stage_id and state to keep them in sync
            self.with_context(skip_stage_permission_check=True).write({
                'stage_id': draft_stage.id,
                'state': draft_stage.state,
            })
        return {'type': 'ir.actions.act_window_close'}

    def action_set_stage_active(self):
        """Set partner stage to Active"""
        active_stage = self.env.ref('partner_stage.partner_stage_active', raise_if_not_found=False)
        if active_stage:
            # Use context to skip permission check since this action itself requires permission
            # Update both stage_id and state to keep them in sync
            self.with_context(skip_stage_permission_check=True).write({
                'stage_id': active_stage.id,
                'state': active_stage.state,
            })
        return {'type': 'ir.actions.act_window_close'}

    def action_set_stage_inactive(self):
        """Set partner stage to Inactive"""
        inactive_stage = self.env.ref('partner_stage.partner_stage_inactive', raise_if_not_found=False)
        if inactive_stage:
            # Use context to skip permission check since this action itself requires permission
            # Update both stage_id and state to keep them in sync
            self.with_context(skip_stage_permission_check=True).write({
                'stage_id': inactive_stage.id,
                'state': inactive_stage.state,
            })
        return {'type': 'ir.actions.act_window_close'}

    def open_child_form(self):
        """
        Open child contact form from the parent partner form view.
        This allows accessing the full contact form to edit all fields including country.
        Integrated from partner_contact_access_link module.
        """
        return {
            "type": "ir.actions.act_window",
            "res_model": "res.partner",
            "res_id": self.id,
            "view_mode": "form",
            "target": "current",
        }
    
    @api.model
    def get_view(self, view_id=None, view_type='form', **options):
        """
        Override to add visual markers for stage required fields
        """
        result = super().get_view(view_id, view_type, **options)
        
        # Only modify form view
        if view_type != 'form':
            return result
        
        # Get all required fields configuration
        required_fields = self.env['partner.required.field'].search([('active', '=', True)])
        if not required_fields:
            return result
        
        # Parse the view architecture
        try:
            doc = etree.XML(result['arch'])
            
            # Add CSS class and placeholder for each required field
            for req_field in required_fields:
                field_name = req_field.field_name
                
                # Find all field elements with this name
                for field_elem in doc.xpath(f"//field[@name='{field_name}']"):
                    # Add a special class for styling
                    current_class = field_elem.get('class', '')
                    if 'o_partner_stage_required_field' not in current_class:
                        field_elem.set('class', f"{current_class} o_partner_stage_required_field".strip())
                    
                    # Add placeholder hint
                    current_placeholder = field_elem.get('placeholder', '')
                    if not current_placeholder:
                        field_elem.set('placeholder', f"⚠ Mandatory field for approval stage")
            
            # Convert back to string
            result['arch'] = etree.tostring(doc, encoding='unicode')
        except Exception as e:
            # If anything goes wrong, return original view
            pass
        

        
        # Validate company contacts must have child contacts
        if not self.env.context.get('skip_child_contact_check'):
            for partner in self:
                partner._check_company_has_child_contacts()
        
        return result
