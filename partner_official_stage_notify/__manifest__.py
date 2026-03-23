# -*- coding: utf-8 -*-
{
    'name': 'Partner Official Stage Notification',
    'version': '18.0.1.2.0',
    'category': 'Sales/CRM',
    'summary': '客户正式合作阶段管理：必填字段验证 + 财务邮件通知',
    'description': """
Partner Official Stage Notification
====================================

This module provides customer stage management with automatic validation and notification features:

* Define customer stages with configurable required fields
* Validate required fields when moving to official cooperation stage
* Send email notifications to finance team when customer becomes official
* Multi-company support with isolated configurations
* Prevent duplicate notifications

    """,
    'author': 'sander lin',
    'website': 'https://www.kian.com.cn',
    'depends': ['base', 'contacts', 'mail', 'partner_stage'],
    'data': [
        'security/ir.model.access.csv',
        'data/mail_template_data.xml',
        'views/res_partner_views.xml',
        'views/res_company_views.xml',
    ],
    'installable': True,
    'application': False,
    'auto_install': False,
    'license': 'LGPL-3',
}
