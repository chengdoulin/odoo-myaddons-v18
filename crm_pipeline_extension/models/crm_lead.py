# -*- coding: utf-8 -*-
from odoo import api, fields, models, _
from odoo.exceptions import UserError
from datetime import date


class CrmLead(models.Model):
    _inherit = 'crm.lead'

    # 增强标准的 Expected Closing 字段
    date_deadline = fields.Date(
        required=True,
        tracking=True,
        help='Expected closing date. The system will track changes to this date.'
    )
    
    # 机率字段
    probability_level = fields.Selection(
        [
            ('25', '< 25%'),
            ('50', '< 50%'),
            ('75', '< 75%'),
            ('100', '< 100%'),
        ],
        string='Probability',
        required=True,
        tracking=True,
        help='Probability level of closing this opportunity'
    )
    
    # 记录上一次的 Expected Closing
    previous_date_deadline = fields.Date(
        string='Previous Expected Closing',
        readonly=True,
        help='Previous Expected Closing date, used to track date changes'
    )
    
    # 记录 Expected Closing 的最后修订日期
    date_deadline_revision_date = fields.Datetime(
        string='Expected Closing Revision Date',
        readonly=True,
        help='Date and time when Expected Closing was last modified'
    )
    
    # 用于显示的日期字段（只显示日期部分）
    create_date_display = fields.Date(
        string='Create Date Display',
        compute='_compute_date_displays',
        store=False
    )
    
    date_deadline_revision_date_display = fields.Date(
        string='Revision Date Display',
        compute='_compute_date_displays',
        store=False
    )
    
    date_closed_display = fields.Date(
        string='Closed Date Display',
        compute='_compute_date_displays',
        store=False
    )
    
    @api.depends('create_date', 'date_deadline_revision_date', 'date_closed')
    def _compute_date_displays(self):
        """计算用于显示的日期字段"""
        for lead in self:
            if lead.create_date:
                lead.create_date_display = lead.create_date.date()
            else:
                lead.create_date_display = False
                
            if lead.date_deadline_revision_date:
                lead.date_deadline_revision_date_display = lead.date_deadline_revision_date.date()
            else:
                lead.date_deadline_revision_date_display = False
                
            if lead.date_closed:
                lead.date_closed_display = lead.date_closed.date()
            else:
                lead.date_closed_display = False
    
    # 移除computed字段，改用方法来判断
    def _is_overdue(self):
        """判断是否过期"""
        if self.date_deadline:
            return date.today() > self.date_deadline
        return False
    
    def _get_overdue_days(self):
        """获取过期天数"""
        if self.date_deadline and date.today() > self.date_deadline:
            return (date.today() - self.date_deadline).days
        return 0

    def write(self, vals):
        """写入时记录 date_deadline 的变更"""
        for lead in self:
            if 'date_deadline' in vals and vals['date_deadline'] != lead.date_deadline:
                vals['previous_date_deadline'] = lead.date_deadline
                vals['date_deadline_revision_date'] = fields.Datetime.now()
        
        result = super(CrmLead, self).write(vals)
        
        # 不在write中自动移动阶段，避免无限循环
        # 改为只通过定时任务来处理过期商机的阶段移动
        
        return result

    def _check_and_move_to_overdue_stage(self):
        """检查并自动移动到DueDate阶段（仅供定时任务调用）"""
        overdue_stage = self.env.ref('crm_pipeline_extension.crm_stage_overdue', raise_if_not_found=False)
        if not overdue_stage:
            return
        
        for lead in self:
            # 如果已过期且不在Lost或Won阶段，移动到DueDate阶段
            if lead._is_overdue() and not lead.probability in [0, 100]:
                if lead.stage_id != overdue_stage:
                    # 直接使用SQL更新，完全避免触发ORM的write
                    self.env.cr.execute("""
                        UPDATE crm_lead 
                        SET stage_id = %s 
                        WHERE id = %s
                    """, (overdue_stage.id, lead.id))
                    # 清除缓存
                    lead.invalidate_recordset(['stage_id'])

    def action_set_lost(self, **additional_values):
        """重写Lost按钮动作，强制要求填写丢单原因并移动到Lost阶段"""
        # 检查是否已经有lost_reason
        if not additional_values.get('lost_reason_id'):
            # 打开向导要求填写丢单原因
            return {
                'name': _('Lost Reason'),
                'type': 'ir.actions.act_window',
                'res_model': 'crm.lead.lost',
                'view_mode': 'form',
                'target': 'new',
                'context': {
                    'default_lead_id': self.id,
                    'active_id': self.id,
                    'active_ids': self.ids,
                },
            }
        
        # 如果有lost_reason，继续原有流程
        result = super(CrmLead, self).action_set_lost(**additional_values)
        
        # 确保设置 date_closed
        if not self.date_closed:
            self.write({'date_closed': fields.Datetime.now()})
        
        # 移动到Lost阶段
        lost_stage = self.env.ref('crm_pipeline_extension.crm_stage_lost', raise_if_not_found=False)
        if lost_stage:
            self.write({'stage_id': lost_stage.id})
        
        return result

    @api.model
    def _cron_check_overdue_leads(self):
        """定时任务：检查并更新过期的leads"""
        today = date.today()
        overdue_leads = self.search([
            ('date_deadline', '<', today),
            ('probability', 'not in', [0, 100]),  # 排除已Lost或Won的
        ])
        overdue_leads._check_and_move_to_overdue_stage()

    def action_set_won(self):
        """重写Won按钮，确保不会被DueDate阶段影响"""
        result = super(CrmLead, self).action_set_won()
        return result
