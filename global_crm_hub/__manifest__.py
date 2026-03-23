# -*- coding: utf-8 -*-
{
    'name': 'Global CRM Hub',
    'version': '18.0.2.4.0',
    'category': 'Customer Relationship Management',
    'summary': 'Central hub for global CRM data synchronization',
    'description': '''
Global CRM Hub Module
=====================

This module is part of the Hub-and-Spoke global CRM synchronization system.
It should be installed on the central CRM server (Hong Kong/Singapore).

Features:
---------
* Creates a dedicated sync_bot system user for data synchronization
* Implements access control rules to restrict sync_bot access to approved partners only
* Provides secure XML-RPC API endpoints for spoke servers to pull customer data
* Enforces HTTPS protocol for all synchronization connections

Architecture:
-------------
* Hub Server: Central CRM server with this module installed
* Spoke Servers: Branch office servers that pull data from the hub
* Communication: XML-RPC over HTTPS (one-way: Hub → Spoke)

Security:
---------
* Sync bot user has read-only access to res.partner model
* Access is limited to partners with validated = True
* No write, create, or delete permissions granted to sync bot
* All connections must use HTTPS protocol

Requirements:
-------------
* Odoo 18 Community Edition
* partner_tier_validation module (for validated field)
* HTTPS configured with valid SSL certificate

Version History:
----------------
18.0.1.0.0:
    - Initial release
    - Created sync_bot system user
    - Implemented access control rules for approved partners only
    - Configured read-only permissions for sync bot
    ''',
    'author': 'sander lin',
    'website': 'https://www.kian.com.cn',
    'depends': [
        'base',
        'crm',
        'partner_official_stage_notify',
    ],
    'data': [
        'security/ir.model.access.csv',
        'security/record_rules.xml',
        'data/sync_bot_user.xml',
        'views/res_company_views.xml',
    ],
    'installable': True,
    'application': False,
    'auto_install': False,
    'license': 'LGPL-3',
}
