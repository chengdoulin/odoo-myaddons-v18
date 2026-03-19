# -*- coding: utf-8 -*-
{
    'name': 'Parent Chart of Account',
    'version': '18.0.4.0.0',
    'category': 'Accounting',
    'summary': 'Implement parent-child account hierarchy for chart of accounts with data export/import',
    'author': 'sander lin',
    'website': 'www.kian.com.cn',
    'description': '''
        这个模块主要用来扩展Odoo的会计科目表中各个科目没有父子层级架构
        
        Features:
        - Direct parent-child account relationships
        - Hierarchical balance display
        - Compatible with existing Odoo functionality
        - Support for financial reports
        - Export/Import chart of accounts data
        - Automatic installation of predefined chart of accounts
        
        New in v1.1.0:
        - Added chart of accounts export wizard
        - Support for automatic data installation
        - Backup and restore functionality
        - Hong Kong trading company chart of accounts template
    ''',
    'depends': ['account'],
    'data': [
        'security/ir.model.access.csv',
        'views/account_account_views.xml',
        'views/chart_export_wizard_views.xml',
        'views/chart_import_wizard_views.xml',
        'data/chart_of_accounts_data.xml',
    ],
    'installable': True,
    'application': False,
    'license': 'LGPL-3',
}