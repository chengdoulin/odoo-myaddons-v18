# -*- coding: utf-8 -*-
{
    'name': 'Customer Access Control',
    'version': '18.0.1.2.3',
    'summary': '选择性联系人访问控制 - 灵活的多销售团队权限管理',
    'description': '''
    灵活的联系人访问控制模块
    ========================
    
    本模块提供简单而强大的联系人访问控制机制，采用"选择性控制"策略。
    
    核心特性
    --------
    - **默认开放**：未启用受限访问的联系人对所有用户可见（保持Odoo原生行为）
    - **选择性控制**：可以为特定联系人启用"受限访问"，只有授权用户可以访问
    - **多团队支持**：支持为联系人分配多个销售团队
    - **自动权限**：创建人自动拥有访问权限
    
    访问规则
    --------
    启用"受限访问"的联系人只能被以下用户访问：
    1. 创建人（自动）
    2. 指定销售团队的成员
    3. 拥有"访问所有受限联系人"权限的用户（总部人员）
    4. 系统管理员
    
    使用场景
    --------
    - 客户信息保密：重要客户只能由指定团队访问
    - 跨团队协作：一个客户可以分配给多个销售团队
    - 分公司管理：分公司经理管理多个团队，可以访问所有团队的客户
    - 灵活控制：普通联系人、供应商等不受影响，保持正常访问
    
    优势
    ----
    - ✅ 不需要为所有用户配置权限组
    - ✅ 使用全局规则，自动应用于所有用户
    - ✅ 简单直观的勾选框控制
    - ✅ 完美兼容Odoo的联系人混合管理（客户、供应商、联系人等）
    - ✅ 零学习成本，开箱即用
    ''',
    'author': 'Sander Lin',
    'category': 'Sales/CRM',
    'depends': ['base', 'sales_team', 'crm'],
    'data': [
        'security/customer_security.xml',
        'security/ir.model.access.csv',
        'views/res_partner_views.xml',
        'views/res_config_settings_views.xml',
    ],
    'installable': True,
    'application': False,
    'auto_install': False,
    'license': 'LGPL-3',
}
