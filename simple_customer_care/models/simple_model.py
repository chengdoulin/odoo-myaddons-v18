# -*- coding: utf-8 -*-

from odoo import models, fields, api

class SimpleCustomerCare(models.Model):
    _name = 'simple.customer.care'
    _description = 'Simple Customer Care'
    
    name = fields.Char(string='Name', required=True, default='Customer Care Dashboard')
    description = fields.Text(string='Description')
    
    # Real-time statistics fields
    my_customers_count = fields.Integer(
        string='My Customers Count', 
        compute='_compute_dashboard_stats',
        store=False  # Not stored, computed each time
    )
    today_birthdays_count = fields.Integer(
        string='Today Birthdays Count', 
        compute='_compute_dashboard_stats',
        store=False
    )
    pending_reminders_count = fields.Integer(
        string='Pending Reminders Count', 
        compute='_compute_dashboard_stats',
        store=False
    )
    pending_followups_count = fields.Integer(
        string='Pending Follow-ups Count', 
        compute='_compute_dashboard_stats',
        store=False
    )
    
    @api.depends()
    def _compute_dashboard_stats(self):
        """计算仪表板统计数据"""
        for record in self:
            user_id = self.env.user.id
            
            # 获取用户所在的CRM团队
            user_teams = self.env['crm.team'].search([
                '|', ('user_id', '=', user_id), ('member_ids', 'in', [user_id])
            ])
            
            # 我的客户数量（包括个人和公司）- 基于团队分配
            if user_teams:
                record.my_customers_count = self.env['res.partner'].search_count([
                    ('team_ids', 'in', user_teams.ids)
                ])
            else:
                # 如果用户不在任何团队，则显示直接分配给用户的客户
                record.my_customers_count = self.env['res.partner'].search_count([
                    ('user_id', '=', user_id)
                ])
            
            # 今日生日客户数量（只针对个人）
            today_birthday_customers = self.env['res.partner'].get_today_birthday_customers()
            if user_teams:
                record.today_birthdays_count = len([c for c in today_birthday_customers 
                                                  if any(team.id in user_teams.ids for team in c.team_ids) and not c.is_company])
            else:
                record.today_birthdays_count = len([c for c in today_birthday_customers 
                                                  if c.user_id and c.user_id.id == user_id and not c.is_company])
            
            # 待处理提醒数量
            record.pending_reminders_count = self.env['simple.customer.care.reminder'].search_count([
                ('user_id', '=', user_id),
                ('state', '=', 'pending')
            ])
            
            # 需要回访的客户数量（30天内需要回访的客户）
            from datetime import date, timedelta
            today = date.today()
            thirty_days_later = today + timedelta(days=30)
            if user_teams:
                record.pending_followups_count = self.env['res.partner'].search_count([
                    ('team_ids', 'in', user_teams.ids),
                    ('next_followup_date', '!=', False),
                    ('next_followup_date', '<=', thirty_days_later)
                ])
            else:
                record.pending_followups_count = self.env['res.partner'].search_count([
                    ('user_id', '=', user_id),
                    ('next_followup_date', '!=', False),
                    ('next_followup_date', '<=', thirty_days_later)
                ])
    
    def action_view_customers(self):
        """查看客户（包括个人和公司）- 基于团队分配"""
        user_id = self.env.user.id
        user_teams = self.env['crm.team'].search([
            '|', ('user_id', '=', user_id), ('member_ids', 'in', [user_id])
        ])
        
        if user_teams:
            domain = [('team_ids', 'in', user_teams.ids)]
        else:
            domain = [('user_id', '=', user_id)]
            
        return {
            'type': 'ir.actions.act_window',
            'name': 'My Customers',
            'res_model': 'res.partner',
            'view_mode': 'list,form',
            'target': 'current',
            'views': [
                (self.env.ref('simple_customer_care.view_partner_my_customers_list').id, 'list'),
                (False, 'form')
            ],
            'domain': domain,
            'context': {'default_team_ids': [(6, 0, user_teams.ids)] if user_teams else False},
        }
    
    def action_create_reminder(self):
        """Create reminder"""
        user_id = self.env.user.id
        
        # 获取用户所在的CRM团队
        user_teams = self.env['crm.team'].search([
            '|', ('user_id', '=', user_id), ('member_ids', 'in', [user_id])
        ])
        
        context = {
            'default_user_id': user_id,
            'default_reminder_type': 'custom',
        }
        
        # 如果用户在团队中，添加团队信息到context
        if user_teams:
            context['user_team_ids'] = user_teams.ids
        
        return {
            'type': 'ir.actions.act_window',
            'name': 'Create Care Reminder',
            'res_model': 'simple.customer.care.reminder',
            'view_mode': 'form',
            'target': 'new',
            'context': context,
        }
    
    def action_create_visit_record(self):
        """Create visit record"""
        user_id = self.env.user.id
        
        # 获取用户所在的CRM团队
        user_teams = self.env['crm.team'].search([
            '|', ('user_id', '=', user_id), ('member_ids', 'in', [user_id])
        ])
        
        context = {
            'default_user_id': user_id,
        }
        
        # 如果用户在团队中，添加团队信息到context
        if user_teams:
            context['user_team_ids'] = user_teams.ids
        
        return {
            'type': 'ir.actions.act_window',
            'name': 'Create Visit Record',
            'res_model': 'simple.customer.visit.record',
            'view_mode': 'form',
            'target': 'new',
            'context': context,
        }
    
    def action_view_visit_records(self):
        """View my visit records"""
        return {
            'type': 'ir.actions.act_window',
            'name': 'My Visit Records',
            'res_model': 'simple.customer.visit.record',
            'view_mode': 'list,form',
            'target': 'current',
            'domain': [('user_id', '=', self.env.user.id)],
            'context': {'search_default_group_by_partner': 1},
        }
    
    def action_view_reports(self):
        """查看我的提醒"""
        return {
            'type': 'ir.actions.act_window',
            'name': '我的提醒',
            'res_model': 'simple.customer.care.reminder',
            'view_mode': 'list,form',
            'target': 'current',
            'domain': [('user_id', '=', self.env.user.id)],
            'context': {'search_default_pending': 1},
        }
    
    def action_today_birthdays(self):
        """View today's birthday customers (individuals only)"""
        user_id = self.env.user.id
        user_teams = self.env['crm.team'].search([
            '|', ('user_id', '=', user_id), ('member_ids', 'in', [user_id])
        ])
        
        today_customers = self.env['res.partner'].get_today_birthday_customers()
        # 过滤出个人客户且属于用户团队的客户
        if user_teams:
            individual_customers = [c for c in today_customers 
                                  if not c.is_company and any(team.id in user_teams.ids for team in c.team_ids)]
        else:
            individual_customers = [c for c in today_customers 
                                  if not c.is_company and c.user_id and c.user_id.id == user_id]
            
        return {
            'type': 'ir.actions.act_window',
            'name': 'Today Birthday Customers',
            'res_model': 'res.partner',
            'view_mode': 'list,form',
            'target': 'current',
            'domain': [('id', 'in', [c.id for c in individual_customers])],
        }
    
    def action_pending_reminders(self):
        """View pending reminders"""
        return {
            'type': 'ir.actions.act_window',
            'name': 'Pending Reminders',
            'res_model': 'simple.customer.care.reminder',
            'view_mode': 'list,form',
            'target': 'current',
            'domain': [
                ('user_id', '=', self.env.user.id),
                ('state', '=', 'pending')
            ],
            'context': {'search_default_pending': 1},
        }
    
    def action_pending_followups(self):
        """View pending follow-up customers (within 30 days)"""
        user_id = self.env.user.id
        user_teams = self.env['crm.team'].search([
            '|', ('user_id', '=', user_id), ('member_ids', 'in', [user_id])
        ])
        
        from datetime import date, timedelta
        today = date.today()
        thirty_days_later = today + timedelta(days=30)
        
        if user_teams:
            domain = [
                ('team_ids', 'in', user_teams.ids),
                ('next_followup_date', '!=', False),
                ('next_followup_date', '<=', thirty_days_later)
            ]
        else:
            domain = [
                ('user_id', '=', user_id),
                ('next_followup_date', '!=', False),
                ('next_followup_date', '<=', thirty_days_later)
            ]
            
        return {
            'type': 'ir.actions.act_window',
            'name': 'Pending Follow-ups (Within 30 Days)',
            'res_model': 'res.partner',
            'view_mode': 'list,form',
            'target': 'current',
            'views': [
                (self.env.ref('simple_customer_care.view_partner_followup_list').id, 'list'),
                (False, 'form')
            ],
            'search_view_id': self.env.ref('simple_customer_care.view_partner_followup_search').id,
            'domain': domain,
            'context': {
                'search_default_group_by_followup_date': 1,
                'default_team_ids': [(6, 0, user_teams.ids)] if user_teams else False
            },
        }
    
    def get_dashboard_stats(self):
        """获取仪表板统计数据"""
        user_id = self.env.user.id
        
        # 获取用户所在的CRM团队
        user_teams = self.env['crm.team'].search([
            '|', ('user_id', '=', user_id), ('member_ids', 'in', [user_id])
        ])
        
        # 我的客户数量（包括个人和公司）- 基于团队分配
        if user_teams:
            my_customers_count = self.env['res.partner'].search_count([
                ('team_ids', 'in', user_teams.ids)
            ])
        else:
            # 如果用户不在任何团队，则显示直接分配给用户的客户
            my_customers_count = self.env['res.partner'].search_count([
                ('user_id', '=', user_id)
            ])
        
        # 今日生日客户数量（只针对个人）
        today_birthday_customers = self.env['res.partner'].get_today_birthday_customers()
        if user_teams:
            today_birthdays_count = len([c for c in today_birthday_customers 
                                      if any(team.id in user_teams.ids for team in c.team_ids) and not c.is_company])
        else:
            today_birthdays_count = len([c for c in today_birthday_customers 
                                      if c.user_id and c.user_id.id == user_id and not c.is_company])
        
        # 待处理提醒数量
        pending_reminders_count = self.env['simple.customer.care.reminder'].search_count([
            ('user_id', '=', user_id),
            ('state', '=', 'pending')
        ])
        
        # 需要回访的客户数量（30天内需要回访的客户）
        from datetime import date, timedelta
        today = date.today()
        thirty_days_later = today + timedelta(days=30)
        if user_teams:
            pending_followups_count = self.env['res.partner'].search_count([
                ('team_ids', 'in', user_teams.ids),
                ('next_followup_date', '!=', False),
                ('next_followup_date', '<=', thirty_days_later)
            ])
        else:
            pending_followups_count = self.env['res.partner'].search_count([
                ('user_id', '=', user_id),
                ('next_followup_date', '!=', False),
                ('next_followup_date', '<=', thirty_days_later)
            ])
        
        return {
            'my_customers_count': my_customers_count,
            'today_birthdays_count': today_birthdays_count,
            'pending_reminders_count': pending_reminders_count,
            'pending_followups_count': pending_followups_count,
        }