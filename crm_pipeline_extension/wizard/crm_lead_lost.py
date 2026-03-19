# -*- coding: utf-8 -*-
from odoo import api, fields, models, _
from odoo.exceptions import UserError


class CrmLeadLost(models.TransientModel):
    _inherit = 'crm.lead.lost'

    @api.model
    def default_get(self, fields_list):
        """重写default_get，确保lost_reason_id为必填"""
        res = super(CrmLeadLost, self).default_get(fields_list)
        return res

    def action_lost_reason_apply(self):
        """应用丢单原因时，确保已填写原因"""
        if not self.lost_reason_id:
            raise UserError(_('请选择丢单原因后再继续。'))
        
        # 获取Lost阶段
        lost_stage = self.env.ref('crm_pipeline_extension.crm_stage_lost', raise_if_not_found=False)
        
        # 调用父类方法
        result = super(CrmLeadLost, self).action_lost_reason_apply()
        
        # 如果Lost阶段存在，将商机移动到Lost阶段
        if lost_stage:
            leads = self.env['crm.lead'].browse(self.env.context.get('active_ids', []))
            leads.write({'stage_id': lost_stage.id})
        
        return result
