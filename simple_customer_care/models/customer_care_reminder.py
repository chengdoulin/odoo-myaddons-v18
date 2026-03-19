# -*- coding: utf-8 -*-

from odoo import models, fields, api
from datetime import date, datetime, timedelta

class SimpleCustomerCareReminder(models.Model):
    _name = 'simple.customer.care.reminder'
    _description = 'Simple Customer Care Reminder'
    _order = 'reminder_date desc, priority desc'
    
    name = fields.Char(
        string='Reminder Title',
        required=True,
        help='Title of the care reminder'
    )
    
    partner_id = fields.Many2one(
        'res.partner',
        string='Customer',
        required=True,
        ondelete='cascade',
        help='Related customer'
    )
    
    user_id = fields.Many2one(
        'res.users',
        string='Responsible',
        default=lambda self: self.env.user,
        required=True,
        help='User responsible for handling this reminder'
    )
    
    reminder_type = fields.Selection([
        ('followup', 'Follow-up Reminder'),
        ('custom', 'Custom Reminder')
    ], string='Reminder Type', required=True, default='custom')
    
    reminder_date = fields.Datetime(
        string='Reminder Date',
        required=True,
        help='Specific date and time for the reminder'
    )
    
    description = fields.Text(
        string='Description',
        help='Detailed description of the reminder'
    )
    
    state = fields.Selection([
        ('pending', 'Pending'),
        ('done', 'Done'),
        ('cancelled', 'Cancelled')
    ], string='Status', default='pending', required=True)
    
    priority = fields.Selection([
        ('low', 'Low'),
        ('normal', 'Normal'),
        ('high', 'High'),
        ('urgent', 'Urgent')
    ], string='Priority', default='normal')
    
    company_id = fields.Many2one(
        'res.company',
        string='Company',
        default=lambda self: self.env.company,
        required=True
    )
    
    @api.model
    def _get_partner_domain(self):
        """获取用户可以选择的客户domain"""
        user_id = self.env.user.id
        
        # 获取用户所在的CRM团队
        user_teams = self.env['crm.team'].search([
            '|', ('user_id', '=', user_id), ('member_ids', 'in', [user_id])
        ])
        
        # 构建domain：只显示公司类型的客户，且分配给用户团队的客户
        if user_teams:
            domain = [
                ('is_company', '=', True),  # 只显示公司客户
                ('team_id', 'in', user_teams.ids)  # 分配给用户团队的客户
            ]
        else:
            # 如果用户不在任何团队，显示直接分配给用户的公司客户
            domain = [
                ('is_company', '=', True),  # 只显示公司客户
                ('user_id', '=', user_id)  # 直接分配给用户的客户
            ]
        
        return domain
    
    @api.model
    def create_followup_reminder(self, partner_id, reminder_date=None):
        """创建回访提醒"""
        partner = self.env['res.partner'].browse(partner_id)
        if not reminder_date:
            reminder_date = fields.Datetime.now()
            
        return self.create({
            'name': f'Follow-up Reminder for {partner.name}',
            'partner_id': partner_id,
            'user_id': partner.user_id.id if partner.user_id else self.env.user.id,
            'reminder_type': 'followup',
            'reminder_date': reminder_date,
            'description': f'Need to follow up with customer {partner.name} to understand recent needs and satisfaction.\nLast contact: {partner.last_contact_date}',
            'priority': 'normal'
        })
    
    def action_mark_done(self):
        """标记提醒为已完成"""
        self.write({'state': 'done'})
        # 如果是回访提醒，更新客户的最后联系时间
        if self.reminder_type == 'followup':
            self.partner_id.update_last_contact()
        return True
    
    def action_cancel(self):
        """取消提醒"""
        self.write({'state': 'cancelled'})
        return True
    
    @api.model
    def generate_followup_reminders(self):
        """生成回访提醒"""
        today = date.today()
        
        # 查找需要回访的客户（只针对公司客户）
        customers_need_followup = self.env['res.partner'].search([
            ('next_followup_date', '<=', today),
            ('is_company', '=', True),  # 只针对公司客户
            '|', ('team_id', '!=', False), ('user_id', '!=', False)
        ])
        
        created_count = 0
        for customer in customers_need_followup:
            # 检查是否已经有待处理的回访提醒
            existing_reminder = self.search([
                ('partner_id', '=', customer.id),
                ('reminder_type', '=', 'followup'),
                ('state', '=', 'pending')
            ])
            
            if not existing_reminder:
                self.create_followup_reminder(customer.id)
                created_count += 1
                
                # 更新下次回访日期
                if customer.followup_interval:
                    customer.next_followup_date = today + timedelta(days=customer.followup_interval)
        
        return created_count