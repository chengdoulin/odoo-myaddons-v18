# -*- coding: utf-8 -*-
from odoo import api, fields, models, _

class ResPartner(models.Model):
    _inherit = 'res.partner'
    
    @api.model
    def _get_default_is_restricted(self):
        """
        Auto-check 'is_restricted' when creating partner from:
        - CRM (crm.lead)
        - Sale Order (sale.order)
        - Sales menu
        
        BUT NOT for:
        - Child contacts (type='contact')
        - Address types (type='invoice', 'delivery', 'other')
        """
        # Check context for default values or active model
        ctx = self.env.context
        
        # 如果是创建子联系人或地址，不自动勾选
        # type 可能的值: 'contact'(联系人), 'invoice'(发票地址), 'delivery'(收货地址), 'other'(其他地址)
        partner_type = ctx.get('default_type', '')
        if partner_type in ['contact', 'invoice', 'delivery', 'other']:
            return False
        
        # 如果有 parent_id，说明是子联系人，不自动勾选
        if ctx.get('default_parent_id'):
            return False
        
        # Check if coming from CRM or Sales (主客户)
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
    
    # 核心字段：是否启用访问控制
    is_restricted = fields.Boolean(
        string='Restricted Access',
        default=_get_default_is_restricted,
        tracking=True,
        help='Enable access control for this contact.\n\n'
             'When enabled, only the following users can access this contact:\n'
             '• Creator (you)\n'
             '• Members of assigned sales teams\n'
             '• Users with "Access All Restricted Contacts" permission\n'
             '• System administrators\n\n'
             'When disabled, all users can access this contact (default Odoo behavior).'
    )
    
    # 支持多个销售团队
    team_ids = fields.Many2many(
        comodel_name='crm.team',
        relation='res_partner_crm_team_rel',
        column1='partner_id',
        column2='team_id',
        string='Authorized Sales Teams',
        tracking=True,
        help='Members of these sales teams can access this contact.\n'
             'Only effective when "Restricted Access" is enabled.'
    )
    
    def _get_team_ids_domain(self):
        """
        team_ids 字段的 domain - 允许选择任意销售团队
        业务员可以自由选择任何团队来分配客户访问权限
        """
        return []
    
    @api.model_create_multi
    def create(self, vals_list):
        """创建联系人时的处理（支持批量创建）"""
        ctx = self.env.context
        
        for vals in vals_list:
            is_child_or_address = False
            
            if vals.get('parent_id'):
                is_child_or_address = True
            if ctx.get('default_parent_id'):
                is_child_or_address = True
            
            partner_type = vals.get('type', ctx.get('default_type', ''))
            if partner_type in ['contact', 'invoice', 'delivery', 'other']:
                is_child_or_address = True
            
            if is_child_or_address and 'is_restricted' not in vals:
                vals['is_restricted'] = False
            elif 'is_restricted' not in vals:
                if self._get_default_is_restricted():
                    vals['is_restricted'] = True
        
        return super(ResPartner, self).create(vals_list)
    
    def write(self, vals):
        """更新联系人时的处理"""
        return super(ResPartner, self).write(vals)
