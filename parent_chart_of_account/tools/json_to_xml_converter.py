#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
JSON to XML Converter for Chart of Accounts

This script converts the JSON export file to XML format suitable for Odoo installation.

Usage:
1. Place your JSON export file in the same directory as this script
2. Run: python json_to_xml_converter.py your_json_file.json
3. The script will generate chart_of_accounts_data.xml
"""

import json
import sys
import os
from datetime import datetime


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


def get_group_reference(group_name):
    """Get XML reference for account group"""
    if not group_name:
        return None
        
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
    
    return group_mapping.get(group_name)


def convert_json_to_xml(json_file_path, output_file_path=None):
    """Convert JSON export to XML data file"""
    
    print(f"🔄 Converting {json_file_path} to XML format...")
    
    # Read JSON file
    try:
        with open(json_file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except Exception as e:
        print(f"❌ Error reading JSON file: {e}")
        return False
    
    # Extract account data
    accounts = data.get('accounts', [])
    company_name = data.get('company_name', 'Unknown Company')
    export_date = data.get('export_date', datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
    total_accounts = len(accounts)
    
    print(f"📊 Found {total_accounts} accounts from {company_name}")
    
    # Create account code to parent code mapping
    code_to_parent = {}
    for account in accounts:
        if account.get('parent_code'):
            code_to_parent[account['code']] = account['parent_code']
    
    # Generate XML content
    xml_content = f'''<?xml version="1.0" encoding="utf-8"?>
<odoo>
    <!-- 
    Chart of Accounts Data for {company_name}
    Converted from JSON export on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
    Original export date: {export_date}
    Total accounts: {total_accounts}
    
    This file contains the complete chart of accounts structure including:
    - Account codes and names
    - Account types and properties
    - Parent-child relationships
    - Detailed account flags
    -->
    <data noupdate="1">
'''
    
    # First pass: Create accounts without parent references
    print("🏗️  Generating account records...")
    for i, account in enumerate(accounts, 1):
        if i % 50 == 0:
            print(f"   Processing account {i}/{total_accounts}")
        
        # Clean account code for XML ID
        xml_id = f"account_{account['code'].replace('.', '_').replace('-', '_').replace('/', '_').replace(' ', '_').replace('(', '').replace(')', '')}"
        
        xml_content += f'''
        <!-- Account: {account['code']} - {account['name']} -->
        <record id="{xml_id}" model="account.account">
            <field name="code">{escape_xml(account['code'])}</field>
            <field name="name">{escape_xml(account['name'])}</field>
            <field name="account_type">{account['account_type']}</field>
            <field name="is_detailed" eval="{account['is_detailed']}"/>
            <field name="deprecated" eval="{account['deprecated']}"/>
            <field name="reconcile" eval="{account['reconcile']}"/>'''
        
        if account.get('note'):
            xml_content += f'''
            <field name="note">{escape_xml(account['note'])}</field>'''
        
        # Handle group_id reference
        if account.get('group_id_name'):
            group_ref = get_group_reference(account['group_id_name'])
            if group_ref:
                xml_content += f'''
            <field name="group_id" ref="{group_ref}"/>'''
        
        # Handle currency_id reference
        if account.get('currency_id_name') and account['currency_id_name'] != 'HKD':
            xml_content += f'''
            <field name="currency_id" ref="base.{account['currency_id_name']}"/>'''
        
        xml_content += '''
        </record>'''
    
    # Second pass: Update parent references
    print("🔗 Setting up parent-child relationships...")
    parent_updates = []
    for account in accounts:
        if account.get('parent_code'):
            child_xml_id = f"account_{account['code'].replace('.', '_').replace('-', '_').replace('/', '_').replace(' ', '_').replace('(', '').replace(')', '')}"
            parent_xml_id = f"account_{account['parent_code'].replace('.', '_').replace('-', '_').replace('/', '_').replace(' ', '_').replace('(', '').replace(')', '')}"
            
            parent_updates.append(f'''
        <!-- Set parent for {account['code']} -->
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
    
    # Save XML file
    if not output_file_path:
        output_file_path = 'chart_of_accounts_data.xml'
    
    try:
        with open(output_file_path, 'w', encoding='utf-8') as f:
            f.write(xml_content)
        
        print(f"✅ XML file generated: {output_file_path}")
        print(f"📊 Summary:")
        print(f"   - Total accounts: {total_accounts}")
        print(f"   - Parent-child relationships: {len(parent_updates)}")
        print(f"   - Company: {company_name}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error saving XML file: {e}")
        return False


def main():
    """Main function"""
    if len(sys.argv) < 2:
        print("Usage: python json_to_xml_converter.py <json_file_path> [output_xml_path]")
        print("Example: python json_to_xml_converter.py chart_export.json")
        return
    
    json_file = sys.argv[1]
    output_file = sys.argv[2] if len(sys.argv) > 2 else None
    
    if not os.path.exists(json_file):
        print(f"❌ JSON file not found: {json_file}")
        return
    
    success = convert_json_to_xml(json_file, output_file)
    
    if success:
        print("\n🎉 Conversion completed successfully!")
        print("\nNext steps:")
        print("1. Copy the generated XML file to your module's data/ directory")
        print("2. Ensure __manifest__.py includes the data file")
        print("3. Install/upgrade the module in target environments")
    else:
        print("\n❌ Conversion failed!")


if __name__ == '__main__':
    main()