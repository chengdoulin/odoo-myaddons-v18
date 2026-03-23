# -*- coding: utf-8 -*-
{
    'name': 'Global CRM Spoke',
    'version': '18.0.2.4.0',
    'category': 'Customer Relationship Management',
    'summary': 'Branch office module for global CRM data synchronization',
    'description': '''
Global CRM Spoke Module
=======================

This module is part of the Hub-and-Spoke global CRM synchronization system.
It should be installed on branch office servers to pull customer data from the central hub.

Features:
---------
* Configuration model to store hub server connection details
* XML-RPC client for secure communication with hub server
* Intelligent deduplication using VAT and name+phone matching
* Incremental synchronization based on write_date timestamps
* Automatic scheduled synchronization tasks
* Manual sync trigger with progress indicators
* Field locking for synchronized records
* Comprehensive error handling and retry mechanisms
* Detailed logging for monitoring and troubleshooting

Architecture:
-------------
* Hub Server: Central CRM server with global_crm_hub module
* Spoke Server: Branch office server with this module installed
* Communication: XML-RPC over HTTPS (one-way: Hub → Spoke)

Synchronization Logic:
----------------------
1. Connect to hub server using XML-RPC over HTTPS
2. Authenticate using API key
3. Query approved partners modified since last sync
4. Match partners using VAT (priority) or name+phone (fallback)
5. Create new partners or update existing ones
6. Mark synchronized partners with x_source='central_hub'
7. Lock key fields to prevent local modifications
8. Update last sync timestamp

Security:
---------
* HTTPS required for all connections
* API key encrypted storage
* Connection timeout and retry mechanisms
* Read-only access to hub data
* Field locking for synchronized records

Requirements:
-------------
* Odoo 18 Community Edition
* partner_tier_validation module (for validated field)
* Network access to hub server via HTTPS
* Python xmlrpc.client library (standard library)

Version History:
----------------
18.0.1.0.0:
    - Initial release
    - Sync configuration model with connection parameters
    - XML-RPC client with timeout and retry mechanisms
    - Intelligent partner matching and deduplication
    - Incremental synchronization with pagination
    - Scheduled and manual sync triggers
    - Field locking for synchronized records
    - Comprehensive logging and error handling
    - Command-line test script for connection testing
    ''',
    'author': 'sander lin',
    'website': 'https://www.kian.com.cn',
    'depends': [
        'base',
        'crm',
    ],
    'data': [
        'security/ir.model.access.csv',
        'views/sync_config_views.xml',
        'views/sync_log_views.xml',
    ],
    'post_init_hook': 'post_init_hook',
    'installable': True,
    'application': False,
    'auto_install': False,
    'license': 'LGPL-3',
}
