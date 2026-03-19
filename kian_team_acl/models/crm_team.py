# -*- coding: utf-8 -*-
from odoo import models, fields, api

class CrmTeam(models.Model):
    _inherit = 'crm.team'

    # 添加销售团队管理员字段
    crm_team_manager_ids = fields.Many2many(
        'res.users',
        string='销售团队管理员',
        help='可以管理该销售团队的用户'
    )

    # 扩展销售团队模型，添加相关字段或方法
    @api.model
    def name_search(self, name, args=None, operator='ilike', limit=100):
        # 搜索时只显示当前用户所属的团队或可访问的团队
        user = self.env.user
        if not user.has_group('kian_team_acl.group_all_documents_access'):
            # 获取用户所属的团队
            user_teams = self.env['crm.team'].search([('user_id', '=', user.id)])
            if user_teams:
                # 如果用户有管理的团队，则只显示这些团队
                if args:
                    args = ['&'] + args + [('id', 'in', user_teams.ids)]
                else:
                    args = [('id', 'in', user_teams.ids)]
        return super(CrmTeam, self).name_search(name, args=args, operator=operator, limit=limit)