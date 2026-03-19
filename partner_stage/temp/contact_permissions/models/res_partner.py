# -*- coding: utf-8 -*-
from odoo import api, fields, models, _
from odoo.exceptions import AccessError, ValidationError


class ResPartner(models.Model):
    _inherit = 'res.partner'
    
    # 移除了SQL约束，改为使用Python级别的验证，可以根据用户权限动态调整
    
    def _check_company_has_contacts(self):
        """验证公司联系人是否至少有一个子联系人"""
        user = self.env.user
        
        # 检查用户权限 - 如果用户只有公司联系人权限，则豁免子联系人要求
        has_individual_perm = user.has_group('contact_permissions.group_individual_contact_manager')
        has_company_perm = user.has_group('contact_permissions.group_company_contact_manager')
        has_all_perm = user.has_group('contact_permissions.group_all_contact_manager')
        
        # 如果用户只有公司联系人权限（没有个人联系人权限），则不对子联系人做限制
        if has_company_perm and not has_individual_perm:
            return
            
        for partner in self:
            if partner.is_company and not partner.child_ids:
                raise ValidationError(_("Company contact must have at least one child contact. Please add at least one contact in the contact details section."))

    @api.model_create_multi
    def create(self, vals_list):
        """Override create to enforce contact type permissions"""
        # Ensure vals_list is always a list
        if not isinstance(vals_list, list):
            vals_list = [vals_list]
            
        # Check permissions for each record being created
        for vals in vals_list:
            # Skip empty or invalid vals
            if not vals or not isinstance(vals, dict):
                continue
                
            # Ensure company_type and is_company are synchronized
            if 'company_type' in vals and 'is_company' not in vals:
                vals['is_company'] = (vals['company_type'] == 'company')
            elif 'is_company' in vals and 'company_type' not in vals:
                vals['company_type'] = 'company' if vals['is_company'] else 'person'
            
            # Only check permissions if we're actually creating a contact record
            # (not internal system records)
            if not self.env.context.get('skip_permission_check') and not self.env.context.get('skip_contact_permissions_check'):
                self._check_contact_type_permissions(vals)
                
        partners = super(ResPartner, self).create(vals_list)
        
        # 验证公司联系人是否有子联系人
        for partner in partners:
            if partner.is_company and not self.env.context.get('skip_company_contacts_check'):
                partner._check_company_has_contacts()
                
        return partners

    def write(self, vals):
        """Override write to enforce contact type permissions"""
        # Skip our logic if we're being called by field synchronization
        # This prevents infinite recursion when company_type/is_company fields sync
        if self.env.context.get('skip_contact_permissions_check'):
            return super(ResPartner, self).write(vals)
            
        # Skip our logic if only updating is_company and nothing else
        # This is likely an internal field sync operation
        if len(vals) == 1 and 'is_company' in vals:
            return super(ResPartner, self).write(vals)
            
        # Ensure company_type and is_company are synchronized
        if 'company_type' in vals and 'is_company' not in vals:
            vals['is_company'] = (vals['company_type'] == 'company')
        elif 'is_company' in vals and 'company_type' not in vals:
            vals['company_type'] = 'company' if vals['is_company'] else 'person'
            
        if 'is_company' in vals or 'company_type' in vals:
            self._check_contact_type_permissions(vals)
            
        # Use context to skip our checks during the actual write
        result = super(ResPartner, self.with_context(skip_contact_permissions_check=True)).write(vals)
        
        # 验证公司联系人是否有子联系人
        # 如果修改了is_company或company_type，需要验证
        if ('is_company' in vals or 'company_type' in vals) and not self.env.context.get('skip_company_contacts_check'):
            for partner in self:
                if partner.is_company:
                    partner._check_company_has_contacts()
                    
        return result

    def _check_contact_type_permissions(self, vals):
        """
        Check if user has permission to create/modify the contact type
        """
        # Skip check for superuser and system operations
        if self.env.su or self.env.context.get('install_mode') or self.env.context.get('skip_permission_check'):
            return
            
        # Skip check if vals is empty or not a dict
        if not vals or not isinstance(vals, dict):
            return
            
        # Skip check if this is a system user or internal operation
        user = self.env.user
        if not user or user.id == 1:  # Skip for system user
            return

        # Get the contact type - handle both is_company and company_type fields
        is_company = vals.get('is_company')
        company_type = vals.get('company_type')
        
        # Determine is_company value from either field
        if is_company is None and company_type is not None:
            # If company_type is set but is_company is not, derive is_company
            is_company = (company_type == 'company')
        elif is_company is None:
            # If neither field is set, use default value logic
            if not self:
                # For new records, use the default value logic
                try:
                    defaults = self.default_get(['is_company'])
                    is_company = defaults.get('is_company', False)
                except Exception:
                    # If default_get fails, assume individual contact
                    is_company = False
            else:
                # For existing records, use current value
                is_company = self.is_company

        # Check if user has individual contact permissions
        has_individual_perm = user.has_group('contact_permissions.group_individual_contact_manager')
        # Check if user has company contact permissions  
        has_company_perm = user.has_group('contact_permissions.group_company_contact_manager')
        # Check if user has all contact permissions
        has_all_perm = user.has_group('contact_permissions.group_all_contact_manager')

        # Debug logging (remove in production)
        import logging
        _logger = logging.getLogger(__name__)
        _logger.info(f"=== PERMISSION CHECK DEBUG ===")
        _logger.info(f"User: {user.name} (ID: {user.id})")
        _logger.info(f"Raw vals: {vals}")
        _logger.info(f"Computed is_company: {is_company}")
        _logger.info(f"Computed company_type: {company_type}")
        _logger.info(f"User groups: individual={has_individual_perm}, company={has_company_perm}, all={has_all_perm}")
        _logger.info(f"Context: {self.env.context}")

        # If user has all permissions, allow everything
        if has_all_perm:
            return

        # If trying to create/modify company contact
        if is_company:
            if not has_company_perm:
                raise AccessError(_("You don't have permission to create or modify company contacts. "
                                  "Please contact your administrator to get the 'Company Contact Manager' permission."))
        # If trying to create/modify individual contact
        else:
            if not has_individual_perm:
                raise AccessError(_("You don't have permission to create or modify individual contacts. "
                                  "Please contact your administrator to get the 'Individual Contact Manager' permission."))

    @api.model
    def default_get(self, fields_list):
        """Set default contact type based on user permissions"""
        defaults = super(ResPartner, self).default_get(fields_list)
        
        user = self.env.user
        
        # Check user permissions
        has_individual_perm = user.has_group('contact_permissions.group_individual_contact_manager')
        has_company_perm = user.has_group('contact_permissions.group_company_contact_manager')
        has_all_perm = user.has_group('contact_permissions.group_all_contact_manager')
        
        # Set defaults for both is_company and company_type fields
        if has_all_perm:
            # User has all permissions, keep default behavior
            pass
        elif has_company_perm and not has_individual_perm:
            # User can only create companies
            if 'is_company' in fields_list:
                defaults['is_company'] = True
            if 'company_type' in fields_list:
                defaults['company_type'] = 'company'
        elif has_individual_perm and not has_company_perm:
            # User can only create individuals
            if 'is_company' in fields_list:
                defaults['is_company'] = False
            if 'company_type' in fields_list:
                defaults['company_type'] = 'person'
                
        return defaults

    # search_read 方法已被移除，以避免与 kian_customer_acl 模块的记录规则冲突
    # contact_permissions 模块现在只在创建和编辑时进行权限验证
    # 记录的可见性由 kian_customer_acl 模块的销售团队规则控制