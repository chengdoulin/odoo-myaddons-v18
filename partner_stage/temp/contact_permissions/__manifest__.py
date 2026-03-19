# -*- coding: utf-8 -*-
{
    'name': 'Contact Permissions',
    'version': '18.0.2.3',
    'category': 'Contacts',
    'summary': 'Manage contact creation permissions for individuals and companies (Compatible with kian_customer_acl)',
    'description': """
        联系人权限管理模块 (兼容销售团队访问控制)
        Contact Permissions Management Module (Compatible with Sales Team ACL)
        
        功能特性 / Features:
        - 创建三个用户组：个人联系人管理员、公司联系人管理员、全部联系人管理员
        - Create three user groups: Individual Contact Manager, Company Contact Manager, All Contact Manager
        
        权限规则 / Permission Rules:
        - 个人联系人管理员：只能创建和编辑个人联系人 (is_company=False)
        - Individual Contact Manager: Can only create and edit individual contacts (is_company=False)
        
        - 公司联系人管理员：只能创建和编辑公司联系人 (is_company=True)
        - Company Contact Manager: Can only create and edit company contacts (is_company=True)
        
        - 全部联系人管理员：可以创建和编辑所有类型的联系人
        - All Contact Manager: Can create and edit all types of contacts
        
        兼容性 / Compatibility:
        - 与 kian_customer_acl 模块完全兼容
        - Compatible with kian_customer_acl module
        - 记录可见性由销售团队规则控制，本模块只控制创建/编辑权限
        - Record visibility controlled by sales team rules, this module only controls create/edit permissions
        
        实现方式 / Implementation:
        - 安全组定义 / Security group definitions
        - 后端权限验证 / Backend permission validation (create/edit only)
        - 用户可以访问自己的记录 / Users can access their own records
        
        注意 / Note:
        - 本模块只提供创建/编辑权限控制，不影响记录可见性
        - This module only provides create/edit permission control, does not affect record visibility
        - 可与基于销售团队的访问控制模块同时使用
        - Can be used together with sales team based access control modules
    """,
    'author': 'sander lin',
    'website': 'https://www.kian.com.cn',
    'depends': ['base', 'contacts'],
    'data': [
        'security/contact_security.xml',
        'security/ir.model.access.csv',
        'views/res_partner_views.xml',
        'data/partner_constraints.xml',
    ],
    'installable': True,
    'application': False,
    'auto_install': False,
    'license': 'LGPL-3',
}