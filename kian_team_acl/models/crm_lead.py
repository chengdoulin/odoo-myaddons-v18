# -*- coding: utf-8 -*-
from odoo import models, fields, api

class CrmLead(models.Model):
    _inherit = 'crm.lead'

    @api.model
    def _search(self, domain, offset=0, limit=None, order=None, access_rights_uid=None):
        # 检查当前用户是否有访问所有单据的权限或是否为系统管理员
        user = self.env.user
        if not (user.has_group('kian_team_acl.group_all_documents_access') or user.has_group('base.group_system')):
            # 限制用户只能看到自己的线索或自己团队的线索
            # 修复：使用 team_id.member_ids 而不是 team_id.user_id
            # team_id.user_id 是团队负责人，team_id.member_ids 是团队成员
            user_domain = ['|', ('user_id', '=', user.id), ('team_id.member_ids', '=', user.id)]
            # 如果原始domain不为空，使用'&'连接两个domain
            if domain:
                domain = ['&'] + domain + user_domain
            else:
                domain = user_domain
        # 移除access_rights_uid参数，因为BaseModel._search不接受这个参数
        return super(CrmLead, self)._search(domain, offset=offset, limit=limit, order=order)