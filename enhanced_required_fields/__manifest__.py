# -*- coding: utf-8 -*-
{
    'name': 'Enhanced Required Fields',
    'version': '18.0.1.0.0',
    'category': 'Technical',
    'summary': 'Visual indicators for required fields - Production Ready',
    'description': """
Enhanced Required Fields Module
================================

Production-ready module that adds clear visual indicators (red asterisk *) 
to all required fields across Odoo forms.

Key Features:
-------------
* Automatic red asterisk (*) for all required fields
* Works with standard and custom modules
* Supports dynamic/conditional required fields
* Zero configuration - works immediately after installation
* Lightweight implementation (30 lines of code)
* Mobile-responsive design
* High contrast mode support
* Production tested and stable

Technical Details:
------------------
* Patches FormLabel component for maximum compatibility
* Uses Odoo's native field evaluation system
* No performance impact
* Compatible with Odoo 18.0

Version History:
----------------
* 18.0.1.0.0 (2025-11-18) - Production release
  - Simplified implementation using community best practices
  - Stable and tested in production environment
  - Automatic support for all models and custom fields
    """,
    'author': 'Sander Lin',
    'website': 'https://www.kian.com.cn',
    'license': 'LGPL-3',
    'depends': [
        'base',
        'web',
    ],
    'data': [
        'views/res_config_settings_views.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'enhanced_required_fields/static/src/css/required_fields.css',
            'enhanced_required_fields/static/src/js/required_field_enhancer.js',
        ],
    },
    'installable': True,
    'application': False,
    'auto_install': False,
}
