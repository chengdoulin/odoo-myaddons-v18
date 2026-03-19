# -*- coding: utf-8 -*-
{
    'name': '销售团队成员显示',
    'version': '18.0.1.0.0',
    'category': 'Sales/CRM',
    'summary': '为普通用户显示销售团队成员列表（只读）',
    'description': """
销售团队成员显示模块
===================
此模块将销售团队成员菜单项添加到CRM和销售模块中，方便普通用户查看团队成员信息。

功能特点：
---------
* 在CRM菜单中显示团队成员（客户菜单前）
* 在销售菜单中显示团队成员（订单/客户菜单前）
* 隐藏创建按钮，防止误操作
* 只读视图，用户只能查看不能修改
    """,
    'author': 'Sander Lin',
    'website': 'https://www.kian.com.cn',
    'depends': ['crm', 'sale', 'sales_team'],
    'data': [
        'security/ir.model.access.csv',
        'views/crm_team_member_views.xml',
    ],
    'installable': True,
    'application': False,
    'auto_install': False,
    'license': 'LGPL-3',
}
