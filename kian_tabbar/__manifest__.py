# -*- coding: utf-8 -*-
{
    'name': "Kian Multi Tabs",
    'summary': "在Odoo中实现多标签页功能",
    'description': """
        Kian Multi Tabs
        ===============
        
        这个模块为Odoo提供了多标签页功能，允许用户同时打开多个应用页面而不需要关闭当前页面。
        
        主要功能：
        * 支持多个标签页同时打开
        * 标签页之间可以快速切换
        * 支持关闭单个标签页、其他标签页或所有标签页
        * 支持标签页的前进和后退导航
        * 响应式设计，适配不同屏幕尺寸
    """,
    'version': '18.0.1.0.1',
    'depends': ['base', 'web'],
    'author': 'sander lin',
    'website': 'https://www.kian.com.cn',
    'category': 'Web',
    'license': 'LGPL-3',
    'installable': True,
    'auto_install': False,
    'application': False,
    'assets': {
        'web.assets_backend': [
            'kian_tabbar/static/src/**/*',
        ],
    },
    'images': ['static/description/icon.png'],
}
