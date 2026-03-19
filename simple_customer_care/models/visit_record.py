# -*- coding: utf-8 -*-

from odoo import models, fields, api
from datetime import date, timedelta

class CustomerVisitRecord(models.Model):
    _name = 'simple.customer.visit.record'
    _description = 'Customer Visit Record'
    _order = 'visit_date desc'
    
    name = fields.Char(
        string='Visit Record',
        compute='_compute_name',
        store=True
    )
    
    partner_id = fields.Many2one(
        'res.partner',
        string='Customer',
        required=True,
        help='Customer being visited'
    )
    
    user_id = fields.Many2one(
        'res.users',
        string='Visitor',
        required=True,
        default=lambda self: self.env.user,
        help='Sales person who performed the visit'
    )
    
    visit_date = fields.Datetime(
        string='Visit Date',
        required=True,
        default=fields.Datetime.now,
        help='Actual visit date and time'
    )
    
    visit_type = fields.Selection([
        ('call_meeting', 'Follow-up Call / Online Meeting'),
        ('visit', 'In-Person Visit'),
        ('email', 'Email Communication'),
        ('other', 'Other')
    ], string='Visit Type', default='call_meeting', required=True)
    
    purpose = fields.Selection([
        ('followup', 'Regular Follow-up'),
        ('sales', 'Sales Visit'),
        ('service', 'After-sales Service'),
        ('complaint', 'Complaint Handling'),
        ('birthday', 'Birthday Greeting'),
        ('other', 'Other')
    ], string='Visit Purpose', default='followup', required=True)
    
    content = fields.Text(
        string='Visit Content',
        help='Detailed content and results of the visit'
    )
    
    result = fields.Selection([
        ('success', 'Success'),
        ('partial', 'Partial Success'),
        ('failed', 'Failed'),
        ('reschedule', 'Need to Reschedule')
    ], string='Visit Result', default='success')
    
    next_action = fields.Text(
        string='Next Action',
        help='Follow-up actions needed based on this visit'
    )
    
    # 自动计算下次回访日期
    auto_schedule_next = fields.Boolean(
        string='Auto Schedule Next Visit',
        default=True,
        help='Automatically calculate next visit date based on customer follow-up interval'
    )
    
    @api.depends('partner_id', 'visit_date', 'visit_type')
    def _compute_name(self):
        """计算记录名称"""
        for record in self:
            if record.partner_id and record.visit_date:
                visit_type_dict = dict(record._fields['visit_type'].selection)
                visit_type_name = visit_type_dict.get(record.visit_type, record.visit_type)
                record.name = f"{record.partner_id.name} - {visit_type_name} ({record.visit_date.strftime('%Y-%m-%d')})"
            else:
                record.name = "New Visit Record"
    
    @api.model_create_multi
    def create(self, vals_list):
        """Automatically update customer's last contact time and next follow-up date when creating visit record"""
        records = super().create(vals_list)
        
        for record in records:
            # 更新客户的最后联系时间
            if record.partner_id:
                record.partner_id.write({
                    'last_contact_date': record.visit_date
                })
                
                # 如果启用自动安排下次回访
                if record.auto_schedule_next and record.partner_id.followup_interval:
                    next_date = record.visit_date.date() + timedelta(days=record.partner_id.followup_interval)
                    record.partner_id.write({
                        'next_followup_date': next_date
                    })
        
        return records
    
    def action_schedule_next_visit(self):
        """手动安排下次访问"""
        if self.partner_id and self.partner_id.followup_interval:
            next_date = self.visit_date.date() + timedelta(days=self.partner_id.followup_interval)
            self.partner_id.write({
                'next_followup_date': next_date
            })
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': '成功',
                    'message': f'已安排下次回访日期：{next_date}',
                    'type': 'success',
                }
            }
    
    def action_create_reminder(self):
        """Create reminder based on visit record"""
        return {
            'type': 'ir.actions.act_window',
            'name': 'Create Care Reminder',
            'res_model': 'simple.customer.care.reminder',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_user_id': self.user_id.id,
                'default_partner_id': self.partner_id.id,
                'default_name': f'Reminder based on visit record - {self.partner_id.name}',
                'default_description': f'Reminder created based on visit record from {self.visit_date.strftime("%Y-%m-%d")}'
            },
        }