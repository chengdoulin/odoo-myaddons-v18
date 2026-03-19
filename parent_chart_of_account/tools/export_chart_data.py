#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Chart of Accounts Data Export Tool

This script exports the current chart of accounts data and generates
XML data files that can be included in the module for automatic installation.

Usage:
    python export_chart_data.py

Requirements:
    - Run this script in an Odoo environment with the parent_chart_of_account module installed
    - The script will connect to the current database and export all account data
"""

import os
import sys
import json
from datetime import datetime

# Add Odoo to Python path (adjust path as needed)
# sys.path.append('/path/to/your/odoo')

try:
    import odoo
    from odoo import api, SUPERUSER_ID
    from odoo.tools import config
except ImportError:
    print("Error: Cannot import Odoo. Please ensure Odoo is in your Python path.")
    sys.exit(1)


def export_chart_data(db_name, company_id=None):
    """Export chart of accounts data from the specified database"""
    
    # Initialize Odoo
    odoo.tools.config.parse_config([])
    config['db_name'] = db_name
    
    # Get database registry
    registry = odoo.registry(db_name)
    
    with registry.cursor() as cr:
        env = api.Environment(cr, SUPERUSER_ID, {})
        
        # Get company
        if company_id:
            company = env['res.company'].browse(company_id)
        else:
            company = env.company
        
        print(f"Exporting chart of accounts for company: {company.name}")
        
        # Get all accounts for the company
        accounts = env['account.account'].search([
            ('company_ids', 'in', company.ids)
        ], order='code')
        
        if not accounts:
            print("No accounts found for the selected company.")
            return None
        
        print(f"Found {len(accounts)} accounts to export.")
        
        # Create account mapping for parent references
        account_id_to_code = {acc.id: acc.code for acc in accounts}
        
        # Generate XML content
        xml_content = generate_xml_data(accounts, account_id_to_code, company)
        
        # Generate JSON content for backup
        json_content = generate_json_data(accounts, account_id_to_code, company)
        
        return xml_content, json_content


def generate_xml_data(accounts, account_id_to_code, company):
    """Generate XML data file content"""
    
    xml_content = f'''<?xml version="1.0" encoding="utf-8"?>
<odoo>
    <!-- 
    Chart of Accounts Data for {company.name}
    Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
    Total accounts: {len(accounts)}
    
    This file contains the complete chart of accounts structure including:
    - Account codes and names
    - Account types and properties
    - Parent-child relationships
    - Detailed account flags
    -->
    <data noupdate="1">
'''
    
    # First pass: Create accounts without parent references
    print("Generating account records...")
    for i, account in enumerate(accounts, 1):
        print(f"Processing account {i}/{len(accounts)}: {account.code} - {account.name}")
        
        # Clean account code for XML ID
        xml_id = f"account_{account.code.replace('.', '_').replace('-', '_').replace('/', '_').replace(' ', '_')}"
        
        xml_content += f'''
        <!-- Account: {account.code} - {account.name} -->
        <record id="{xml_id}" model="account.account">
            <field name="code">{escape_xml(account.code)}</field>
            <field name="name">{escape_xml(account.name)}</field>
            <field name="account_type">{account.account_type}</field>
            <field name="is_detailed" eval="{account.is_detailed}"/>
            <field name="deprecated" eval="{account.deprecated}"/>
            <field name="reconcile" eval="{account.reconcile}"/>'''
        
        if account.note:
            xml_content += f'''
            <field name="note">{escape_xml(account.note)}</field>'''
        
        # Handle group_id reference
        if account.group_id:
            # Try to find a standard reference or use the group name
            group_ref = get_group_reference(account.group_id)
            if group_ref:
                xml_content += f'''
            <field name="group_id" ref="{group_ref}"/>'''
        
        # Handle currency_id reference
        if account.currency_id and account.currency_id != company.currency_id:
            xml_content += f'''
            <field name="currency_id" ref="base.{account.currency_id.name}"/>'''
        
        xml_content += '''
        </record>'''
    
    # Second pass: Update parent references
    print("Setting up parent-child relationships...")
    parent_updates = []
    for account in accounts:
        if account.parent_id:
            parent_code = account_id_to_code.get(account.parent_id.id)
            if parent_code:
                child_xml_id = f"account_{account.code.replace('.', '_').replace('-', '_').replace('/', '_').replace(' ', '_')}"
                parent_xml_id = f"account_{parent_code.replace('.', '_').replace('-', '_').replace('/', '_').replace(' ', '_')}"
                
                parent_updates.append(f'''
        <!-- Set parent for {account.code} -->
        <record id="{child_xml_id}" model="account.account">
            <field name="parent_id" ref="{parent_xml_id}"/>
        </record>''')
    
    # Add parent updates to XML
    if parent_updates:
        xml_content += '''
        
        <!-- Parent-Child Relationships -->'''
        xml_content += ''.join(parent_updates)
    
    xml_content += '''
    </data>
</odoo>'''
    
    return xml_content


def generate_json_data(accounts, account_id_to_code, company):
    """Generate JSON backup data"""
    
    export_data = {
        'company_name': company.name,
        'company_id': company.id,
        'export_date': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'total_accounts': len(accounts),
        'accounts': []
    }
    
    for account in accounts:
        account_data = {
            'id': account.id,
            'code': account.code,
            'name': account.name,
            'account_type': account.account_type,
            'parent_code': account_id_to_code.get(account.parent_id.id) if account.parent_id else None,
            'parent_id': account.parent_id.id if account.parent_id else None,
            'is_detailed': account.is_detailed,
            'deprecated': account.deprecated,
            'reconcile': account.reconcile,
            'note': account.note or '',
            'group_id': account.group_id.id if account.group_id else None,
            'group_name': account.group_id.name if account.group_id else None,
            'currency_id': account.currency_id.id if account.currency_id else None,
            'currency_name': account.currency_id.name if account.currency_id else None,
            'child_count': len(account.child_ids),
            'child_codes': [child.code for child in account.child_ids]
        }
        export_data['accounts'].append(account_data)
    
    return json.dumps(export_data, indent=2, ensure_ascii=False)


def escape_xml(text):
    """Escape XML special characters"""
    if not text:
        return ''
    return (str(text)
            .replace('&', '&amp;')
            .replace('<', '&lt;')
            .replace('>', '&gt;')
            .replace('"', '&quot;')
            .replace("'", '&#39;'))


def get_group_reference(group):
    """Get XML reference for account group"""
    # This is a simplified mapping - you may need to adjust based on your groups
    group_mapping = {
        'Assets': 'account.data_account_type_fixed_assets',
        'Current Assets': 'account.data_account_type_current_assets',
        'Bank and Cash': 'account.data_account_type_liquidity',
        'Current Liabilities': 'account.data_account_type_current_liabilities',
        'Non-current Liabilities': 'account.data_account_type_non_current_liabilities',
        'Equity': 'account.data_account_type_equity',
        'Income': 'account.data_account_type_revenue',
        'Expenses': 'account.data_account_type_expenses',
        'Other Income': 'account.data_account_type_other_income',
        'Cost of Revenue': 'account.data_account_type_direct_costs',
    }
    
    return group_mapping.get(group.name)


def save_files(xml_content, json_content, output_dir='data'):
    """Save the generated files"""
    
    # Create output directory
    os.makedirs(output_dir, exist_ok=True)
    
    # Save XML file
    xml_filename = os.path.join(output_dir, 'chart_of_accounts_data.xml')
    with open(xml_filename, 'w', encoding='utf-8') as f:
        f.write(xml_content)
    print(f"XML data file saved: {xml_filename}")
    
    # Save JSON backup file
    json_filename = os.path.join(output_dir, f'chart_of_accounts_backup_{datetime.now().strftime("%Y%m%d_%H%M%S")}.json')
    with open(json_filename, 'w', encoding='utf-8') as f:
        f.write(json_content)
    print(f"JSON backup file saved: {json_filename}")
    
    return xml_filename, json_filename


def main():
    """Main function"""
    if len(sys.argv) < 2:
        print("Usage: python export_chart_data.py <database_name> [company_id]")
        print("Example: python export_chart_data.py myodoo_db")
        print("Example: python export_chart_data.py myodoo_db 1")
        sys.exit(1)
    
    db_name = sys.argv[1]
    company_id = int(sys.argv[2]) if len(sys.argv) > 2 else None
    
    try:
        print(f"Starting export for database: {db_name}")
        xml_content, json_content = export_chart_data(db_name, company_id)
        
        if xml_content and json_content:
            xml_file, json_file = save_files(xml_content, json_content)
            print("\nExport completed successfully!")
            print(f"Files generated:")
            print(f"  - {xml_file} (for module installation)")
            print(f"  - {json_file} (backup data)")
            print("\nNext steps:")
            print("1. Copy the XML file to your module's data directory")
            print("2. Add the XML file to your module's __manifest__.py data list")
            print("3. Install/upgrade the module in target environments")
        else:
            print("Export failed!")
            
    except Exception as e:
        print(f"Error during export: {e}")
        import traceback
        traceback.print_exc()


if __name__ == '__main__':
    main()