# -*- coding: utf-8 -*-
{
    'name': 'All Clients List',
    'version': '18.0.2.0.0',
    'category': 'Customer Relationship Management',
    'summary': 'View all company clients list with name and country only',
    'description': """
All Clients List
================

This module provides a read-only list of all company clients (customers) 
showing only company name and country.

Features:
---------
- Adds "All Clients" button in CRM menu
- Shows all company-type partners marked as customers
- Read-only view with only name and country fields
- Helps sales team check existing clients before creating duplicates
- Works alongside customer_access_control module

Usage:
------
1. Go to CRM menu
2. Click "All Clients" button
3. View the list of all company clients with name and country
4. Use search to check if a client already exists

Version History:
----------------
1.2.0 (2026-03-07):
- Removed: Server action "View All Clients" from Actions dropdown menu
- Simplified: Now only accessible via CRM menu "📋 All Clients"
- Reason: Avoid confusion for purchasing staff who don't need this feature
- Clean: Simpler and more focused user experience

1.1.3 (2026-03-07):
- Fixed: Removed invalid domain field from server action
- Changed: Using Python code to check if records are customers
- Improved: Action closes silently for suppliers instead of showing error

1.1.2 (2026-03-06):
- Fixed: Added domain filter to only show "View All Clients" for customers
- Improved: Action no longer appears in Suppliers/Vendors views
- Enhanced: Only visible when is_customer = True

1.1.1 (2026-03-06):
- Fixed: Added binding_type and sequence fields to server action
- Improved: Server action should now appear in Actions dropdown
- Note: May need to clear browser cache or restart Odoo to see the action

1.1.0 (2026-03-06):
- Added: "View All Clients" option in Actions dropdown menu
- Feature: Opens All Clients list in a popup dialog window
- Improved: Users can view all clients without leaving current page
- Enhanced: Works in List, Kanban, and Form views
- Perfect for non-multi-tab environments

1.0.8 (2026-03-06):
- Simplified: Reverted to menu-based approach (most reliable)
- Added: Prominent "📋 All Clients" menu with icon at sequence 11
- Improved: Menu appears right after Clients menu for easy access
- Note: This is the simplest and most reliable way in Odoo

1.0.7 (2026-03-06):
- Fixed: XML parsing error in kanban view inheritance
- Changed: Using header element inside kanban/list views for button placement
- Added: Button now appears in both Kanban and List views
- Improved: Simpler and more reliable button implementation

1.0.6 (2026-03-06):
- Added: Prominent "📋 View All Clients" button at the top of Clients Kanban view
- Improved: Large, eye-catching button with blue background banner
- Enhanced: Button appears directly in the Clients view for immediate access
- Removed: Separate menu item (keeping only the submenu under Clients)

1.0.5 (2026-03-06):
- Changed: Added prominent "📋 All Clients" menu item at same level as Clients
- Improved: Menu appears right after Clients menu (sequence 11) for easy access
- Enhanced: Icon added to make it more visible and distinguishable
- Note: Now there are two ways to access: via submenu or via prominent menu item

1.0.4 (2026-03-06):
- Changed: Implemented Server Action for "View All Clients" button
- Added: Action button appears in Clients list/kanban view under "Action" menu
- Improved: More reliable way to access All Clients list from Clients view

1.0.3 (2026-03-06):
- Added: Quick access button "View All Clients" in Clients Kanban view
- Improved: Business users can now quickly jump to All Clients list from Clients view
- Enhanced user experience for checking existing clients

1.0.2 (2026-03-06):
- Fixed: Changed domain filter from customer_rank to is_customer field
- Fixed: Now correctly displays all company clients
- Added: Company field to show which company the client belongs to
- Improved: Menu sequence changed to 15 (appears after Clients menu)
- Improved: Added company field to search and group by options

1.0.1 (2026-03-06):
- Fixed: Moved "All Clients" menu to be under CRM > Clients (as submenu)
- Fixed: Country field now displays correctly in the list
- Improved: Added active field filter (archived clients shown in gray)

1.0.0 (2026-03-06):
- Initial release
- Read-only list view of all company clients
- Shows only company name and country
- Added "All Clients" menu item in CRM
    """,
    'author': 'sander lin',
    'website': 'https://www.kian.com.cn',
    'license': 'LGPL-3',
    'depends': [
        'base',
        'crm',
        'customer_access_control',
    ],
    'data': [
        'security/all_clients_security.xml',
        'security/ir.model.access.csv',
        'views/all_clients_views.xml',
    ],
    'installable': True,
    'auto_install': False,
    'application': False,
}
