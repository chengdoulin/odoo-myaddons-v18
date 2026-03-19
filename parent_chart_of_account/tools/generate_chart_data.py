#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Simple Chart of Accounts Data Generator

Run this script in your Odoo shell to generate the chart of accounts data file:

1. Start Odoo shell:
   python odoo-bin shell -d your_database_name

2. In the shell, run:
   exec(open('myaddons/parent_chart_of_account/tools/generate_chart_data.py').read())

This will generate the data/chart_of_accounts_data.xml file with your current chart of accounts.
"""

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


def get_group_reference(group):
    """Get XML reference for account group"""
    # Common account group mappings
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


def generate_chart_data():
    """Generate chart of accounts data file"""
    
    print("Starting chart of accounts data generation...")
    
    # Get current company
    company = env.company
    print(f"Company: {company.name}")
    
    # Get all accounts for the company
    accounts = env['account.account'].search([
        ('company_ids', 'in', company.ids)
    ], order='code')
    
    if not accounts:
        print("No accounts found for the current company.")
        return
    
    print(f"Found {len(accounts)} accounts to export.")
    
    # Create account mapping for parent references
    account_id_to_code = {acc.id: acc.code for acc in accounts}
    
    # Generate XML content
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
    
    Installation: This data will be automatically loaded when the module is installed.
    -->
    <data noupdate="1">
'''
    
    # First pass: Create accounts without parent references
    print("Generating account records...")
    for i, account in enumerate(accounts, 1):
        if i % 50 == 0:
            print(f"Processing account {i}/{len(accounts)}")
        
        # Clean account code for XML ID
        xml_id = f"account_{account.code.replace('.', '_').replace('-', '_').replace('/', '_').replace(' ', '_').replace('(', '').replace(')', '')}"
        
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
                child_xml_id = f"account_{account.code.replace('.', '_').replace('-', '_').replace('/', '_').replace(' ', '_').replace('(', '').replace(')', '')}"
                parent_xml_id = f"account_{parent_code.replace('.', '_').replace('-', '_').replace('/', '_').replace(' ', '_').replace('(', '').replace(')', '')}"
                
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
    
    # Create data directory if it doesn't exist
    data_dir = 'myaddons/parent_chart_of_account/data'
    os.makedirs(data_dir, exist_ok=True)
    
    # Save XML file
    xml_filename = os.path.join(data_dir, 'chart_of_accounts_data.xml')
    with open(xml_filename, 'w', encoding='utf-8') as f:
        f.write(xml_content)
    
    print(f"Chart of accounts data file generated: {xml_filename}")
    print(f"Total accounts exported: {len(accounts)}")
    print(f"Parent-child relationships: {len(parent_updates)}")
    
    # Generate summary
    detailed_count = len([acc for acc in accounts if acc.is_detailed])
    parent_count = len([acc for acc in accounts if acc.child_ids])
    
    print(f"\nSummary:")
    print(f"- Total accounts: {len(accounts)}")
    print(f"- Detailed accounts: {detailed_count}")
    print(f"- Parent accounts: {parent_count}")
    print(f"- Child accounts: {len(accounts) - parent_count}")
    
    print(f"\nNext steps:")
    print(f"1. The data file has been created at: {xml_filename}")
    print(f"2. Install/upgrade the parent_chart_of_account module in target environments")
    print(f"3. The chart of accounts will be automatically created during installation")
    
    return xml_filename


# Run the generation
if __name__ == '__main__':
    # This will run when executed in Odoo shell
    try:
        result = generate_chart_data()
        if result:
            print(f"\n✅ Success! Chart data generated at: {result}")
        else:
            print("\n❌ Failed to generate chart data")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
else:
    # This will run when imported/executed in Odoo shell
    generate_chart_data()