# -*- coding: utf-8 -*-
{
    'name': 'Kian Team ACL',
    'version': '18.0.0.3.0',
    'category': 'Sales/CRM',
    'summary': '按销售团队和销售员控制销售订单、CRM线索和商机的访问权限',
    'description': '''
        此模块用于控制销售团队和销售员对销售订单、CRM线索和商机的访问权限：
        1. 每个销售团队成员只能访问自己团队的销售订单、CRM线索和商机
        2. 创建"访问所有单据权限"组，拥有该权限的用户可以访问所有单据
        3. 支持用户加入多个销售团队，可以访问所有所属团队的数据
        
        v0.2.0 更新：
        - 修复：使用 team_id.member_ids 而不是 team_id.user_id（团队成员 vs 团队负责人）
        - 修复：添加缺失的 group_all_documents_access 组定义
        - 修复：销售团队访问规则使用 member_ids 而不是 sale_team_id
    ''',
    'author': 'sander lin',
    'depends': ['crm', 'sale'],
    'data': [
        'security/minimal_security.xml',
        'security/ir.model.access.csv',
        'views/kian_team_views.xml',
    ],
    'installable': True,
    'application': False,
    'license': 'LGPL-3',
    'auto_install': False,  # 默认为False
}