# -*- coding: utf-8 -*-
{
    'name': 'Partner Validation Required Fields Check',
    'version': '18.0.1.0.0',
    'category': 'Contacts',
    'summary': 'Check required fields before requesting partner validation',
    'description': """
Partner Validation Required Fields Check
========================================

This module extends the partner tier validation functionality to check required fields
before allowing users to submit validation requests.

Features:
---------
* Validates required fields before "Request Validation" 
* Shows clear error messages listing missing fields
* Differentiates between customer and vendor required fields
* Reduces communication overhead between sales/purchase and finance teams

When a sales person or purchase person clicks "Request Validation", the system will:
1. Check all required fields for the target stage (Active)
2. Consider partner type (customer/vendor) for specific required fields  
3. Show a clear error message if any required fields are missing
4. Only allow validation request if all required fields are filled

This ensures that when the request reaches finance for approval, all necessary
information is already complete, reducing back-and-forth communication.
    """,
    'author': 'sander lin',
    'website': 'www.kian.com.cn',
    'depends': [
        'partner_stage',
        'partner_tier_validation',
    ],
    'data': [],
    'installable': True,
    'auto_install': False,
    'application': False,
    'license': 'AGPL-3',
}