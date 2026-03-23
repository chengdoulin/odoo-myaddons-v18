# -*- coding: utf-8 -*-
{
    'name': 'Simple Customer Care',
    'version': '18.0.1.5.0',
    'category': 'Customer Relationship Management',
    'summary': 'Simple Customer Care Application',
    'description': """
Simple Customer Care Application
================================

A simple customer care application that appears on the Odoo desktop.

Changelog
---------
18.0.1.4.0 (2026-03-06):
- 新增功能:
  * 在 Customer Care 标签页的 Basic Information 组中添加 Attachment (附件) 字段
  * 字段类型: Many2many (关联到 ir.attachment)
  * 位置: 放在 Authorized CRM Teams 字段之后
  * 仅对公司类型 (is_company = True) 显示
  * 使用 many2many_binary widget，支持直接上传和管理多个文档
  * 用于存储与客户关怀相关的文档资料
    """,
    'author': 'sander lin',
    'website': 'https://www.kian.com.cn',
    'license': 'LGPL-3',
    'depends': [
        'base',
        'contacts',
        'crm',
        'customer_access_control',
    ],
    'data': [
        'security/security.xml',
        'security/ir.model.access.csv',
        'views/views_dynamic.xml',
        'views/res_partner_views.xml',
        'views/reminder_views.xml',
        'views/visit_record_views.xml',
        'views/menu.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'simple_customer_care/static/src/css/hide_followup.css',
        ],
    },
    'installable': True,
    'auto_install': False,
    'application': True,
}
