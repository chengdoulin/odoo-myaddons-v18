# -*- coding: utf-8 -*-
{
    'name': 'Brand Series',
    'version': '18.0.1.1.0',
    'category': 'Inventory/Inventory',
    'summary': 'Manage product brands and series',
    'description': """
        品牌和系列管理模块
        - 管理产品品牌信息
        - 管理产品系列信息
        - 支持品牌和系列的关联
        - 产品支持品牌和系列选择
    """,
    'author': 'Your Company',
    'website': 'https://www.yourcompany.com',
    'depends': ['stock', 'product'],
    'data': [
        'security/ir.model.access.csv',
        'views/product_brand_views.xml',
        'views/product_series_views.xml',
        'views/product_template_views.xml',
        'views/menu_views.xml',
    ],
    'installable': True,
    'application': False,
    'auto_install': False,
    'license': 'LGPL-3',
}