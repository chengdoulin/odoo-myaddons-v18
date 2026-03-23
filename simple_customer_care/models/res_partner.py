# -*- coding: utf-8 -*-

from odoo import models, fields, api
from datetime import date, datetime

class ResPartner(models.Model):
    _inherit = 'res.partner'
    
    # 生日字段 - 支持只填月日
    birthday_month = fields.Selection([
        ('01', 'January'), ('02', 'February'), ('03', 'March'), ('04', 'April'),
        ('05', 'May'), ('06', 'June'), ('07', 'July'), ('08', 'August'),
        ('09', 'September'), ('10', 'October'), ('11', 'November'), ('12', 'December')
    ], string='Birthday Month')
    
    birthday_day = fields.Integer(
        string='Birthday Day', 
        help='1-31'
    )
    
    birthday_full = fields.Date(
        string='Full Birthday', 
        help='Optional: Full birthday with year'
    )
    
    # 客户关怀字段
    last_contact_date = fields.Datetime(
        string='Last Contact Date',
        default=fields.Datetime.now,
        help='Last time contacted with the customer'
    )
    
    next_followup_date = fields.Date(
        string='Next Follow-up Date',
        help='Planned date for next follow-up'
    )
    
    followup_interval = fields.Integer(
        string='Follow-up Interval (Days)',
        default=180,
        readonly=True,
        help='Follow-up interval in days, used to automatically calculate next follow-up date'
    )
    
    # 客户关怀团队 - 只读，由 customer_access_control 的 team_ids 自动同步写入此关系表
    # 字段名用 care_team_ids 避免与 customer_access_control 的 team_ids 冲突
    # 数据存储在 simple_customer_care_partner_team_rel，供 all_clients_list 模块使用
    care_team_ids = fields.Many2many(
        comodel_name='crm.team',
        relation='simple_customer_care_partner_team_rel',
        column1='partner_id',
        column2='team_id',
        string='Authorized CRM Teams',
        readonly=True,
        help='Auto-synced from Authorized Sales Teams in Sales & Purchase tab. Read-only.'
    )
    
    # 客户关怀附件
    care_attachments = fields.Many2many(
        comodel_name='ir.attachment',
        relation='simple_customer_care_attachment_rel',
        column1='partner_id',
        column2='attachment_id',
        string='Attachment',
        help='Upload documents related to customer care'
    )
    
    # 关怀提醒关联
    care_reminder_ids = fields.One2many(
        'simple.customer.care.reminder',
        'partner_id',
        string='Care Reminders',
        help='All care reminder records related to this customer'
    )
    
    # 访问记录关联
    visit_record_ids = fields.One2many(
        'simple.customer.visit.record',
        'partner_id',
        string='Visit Records',
        help='All visit records related to this customer'
    )
    
    @api.constrains('birthday_day')
    def _check_birthday_day(self):
        """验证生日日期的有效性"""
        for record in self:
            if record.birthday_day and (record.birthday_day < 1 or record.birthday_day > 31):
                raise ValueError('生日日期必须在1-31之间')
    
    @api.onchange('birthday_month', 'birthday_day')
    def _onchange_birthday_parts(self):
        """当月份或日期改变时，清空完整生日字段"""
        if self.birthday_month or self.birthday_day:
            self.birthday_full = False
    
    @api.onchange('birthday_full')
    def _onchange_birthday_full(self):
        """当完整生日改变时，自动填充月份和日期"""
        if self.birthday_full:
            self.birthday_month = self.birthday_full.strftime('%m')
            self.birthday_day = self.birthday_full.day
    
    @api.onchange('last_contact_date')
    def _onchange_last_contact_date(self):
        """当最后联系时间改变时，自动计算下次回访日期"""
        if self.last_contact_date and self.followup_interval:
            from datetime import timedelta
            # 将 datetime 转换为 date，然后加上间隔天数
            contact_date = self.last_contact_date.date() if isinstance(self.last_contact_date, datetime) else self.last_contact_date
            self.next_followup_date = contact_date + timedelta(days=self.followup_interval)
    
    def get_birthday_display(self):
        """获取生日的显示格式"""
        if self.birthday_full:
            return self.birthday_full.strftime('%Y年%m月%d日')
        elif self.birthday_month and self.birthday_day:
            month_dict = dict(self._fields['birthday_month'].selection)
            return f"{month_dict.get(self.birthday_month)}{self.birthday_day}日"
        return "未设置"
    
    def is_birthday_today(self):
        """检查今天是否是客户生日"""
        today = date.today()
        if self.birthday_full:
            return (self.birthday_full.month == today.month and 
                   self.birthday_full.day == today.day)
        elif self.birthday_month and self.birthday_day:
            return (int(self.birthday_month) == today.month and 
                   self.birthday_day == today.day)
        return False
    
    @api.model
    def get_today_birthday_customers(self):
        """获取今天生日的客户（只返回个人客户）"""
        today = date.today()
        today_month = f"{today.month:02d}"
        today_day = today.day
        
        # 查找今天生日的个人客户
        customers = self.search([
            ('is_company', '=', False),  # 只查找个人客户
            '|',
            '&', ('birthday_month', '=', today_month), ('birthday_day', '=', today_day),
            '&', ('birthday_full', '!=', False), 
                 ('birthday_full', '=', today.replace(year=2000))  # 忽略年份比较
        ])
        
        # 进一步过滤，确保匹配
        result = []
        for customer in customers:
            if customer.is_birthday_today():
                result.append(customer)
        
        return result
    
    def update_last_contact(self):
        """更新最后联系时间为当前时间"""
        self.last_contact_date = fields.Datetime.now()
        # 如果设置了回访间隔，自动计算下次回访日期
        if self.followup_interval:
            from datetime import timedelta
            self.next_followup_date = date.today() + timedelta(days=self.followup_interval)
        return True