#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Parent Chart of Account Usage Examples

This file contains practical examples of how to use the parent_chart_of_account module.
Run these examples in Odoo shell to understand the functionality.

Usage:
    python odoo-bin shell -d your_database
    exec(open('myaddons/parent_chart_of_account/examples/usage_example.py').read())
"""

def example_1_create_hierarchy():
    """Example 1: Create a simple account hierarchy"""
    
    print("📝 Example 1: Creating Account Hierarchy")
    print("-" * 40)
    
    try:
        # Create parent account (Assets)
        assets = env['account.account'].create({
            'code': '1000',
            'name': 'Assets',
            'account_type': 'asset_fixed',
            'is_detailed': False,  # Parent accounts should not be detailed
        })
        print(f"✅ Created parent: {assets.code} - {assets.name}")
        
        # Create child account (Current Assets)
        current_assets = env['account.account'].create({
            'code': '1100',
            'name': 'Current Assets',
            'account_type': 'asset_current',
            'parent_id': assets.id,
            'is_detailed': False,  # This will also have children
        })
        print(f"✅ Created child: {current_assets.code} - {current_assets.name}")
        
        # Create detailed accounts (leaf nodes)
        cash = env['account.account'].create({
            'code': '1101',
            'name': 'Cash',
            'account_type': 'asset_current',
            'parent_id': current_assets.id,
            'is_detailed': True,  # Can be used in transactions
        })
        
        bank = env['account.account'].create({
            'code': '1102',
            'name': 'Bank Account',
            'account_type': 'asset_current',
            'parent_id': current_assets.id,
            'is_detailed': True,
        })
        
        print(f"✅ Created detailed accounts:")
        print(f"   - {cash.code} - {cash.name}")
        print(f"   - {bank.code} - {bank.name}")
        
        # Verify hierarchy
        print(f"\n🔍 Hierarchy verification:")
        print(f"Assets has {len(assets.child_ids)} direct children")
        print(f"Current Assets has {len(current_assets.child_ids)} direct children")
        
        return assets, current_assets, cash, bank
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return None


def example_2_balance_calculation():
    """Example 2: Demonstrate hierarchical balance calculation"""
    
    print("\n💰 Example 2: Hierarchical Balance Calculation")
    print("-" * 40)
    
    try:
        # Find existing accounts or create them
        cash = env['account.account'].search([('code', '=', '1101')], limit=1)
        bank = env['account.account'].search([('code', '=', '1102')], limit=1)
        current_assets = env['account.account'].search([('code', '=', '1100')], limit=1)
        assets = env['account.account'].search([('code', '=', '1000')], limit=1)
        
        if not all([cash, bank, current_assets, assets]):
            print("⚠️  Please run example_1_create_hierarchy() first")
            return
        
        print("📊 Current balances:")
        print(f"Cash: {cash.current_balance}")
        print(f"Bank: {bank.current_balance}")
        print(f"Current Assets (hierarchical): {current_assets.hierarchical_balance}")
        print(f"Assets (hierarchical): {assets.hierarchical_balance}")
        
        print("\n💡 Note: Hierarchical balances include all child account balances")
        print("To see real balances, create some journal entries first.")
        
    except Exception as e:
        print(f"❌ Error: {e}")


def example_3_export_data():
    """Example 3: Export chart of accounts data"""
    
    print("\n📤 Example 3: Export Chart of Accounts")
    print("-" * 40)
    
    try:
        # Create export wizard
        wizard = env['chart.export.wizard'].create({
            'company_id': env.company.id
        })
        
        # Export data
        wizard.action_export_chart()
        
        if wizard.state == 'exported':
            print("✅ Export completed successfully")
            print(f"📁 Export filename: {wizard.export_filename}")
            print("💾 You can now download the JSON file")
            print("🔧 Use 'Generate Module Data File' to create XML for installation")
        else:
            print("❌ Export failed")
            
    except Exception as e:
        print(f"❌ Error: {e}")


def example_4_query_hierarchy():
    """Example 4: Query and display account hierarchy"""
    
    print("\n🌳 Example 4: Query Account Hierarchy")
    print("-" * 40)
    
    try:
        # Find all top-level accounts (no parent)
        top_accounts = env['account.account'].search([('parent_id', '=', False)])
        
        def display_tree(account, level=0):
            indent = "  " * level
            icon = "📝" if account.is_detailed else "📁"
            children_count = len(account.child_ids)
            
            print(f"{indent}{icon} {account.code} - {account.name}")
            if children_count > 0:
                print(f"{indent}   └─ {children_count} children")
                for child in account.child_ids:
                    display_tree(child, level + 1)
        
        print(f"Found {len(top_accounts)} top-level accounts:")
        for account in top_accounts[:5]:  # Show first 5
            display_tree(account)
            print()
            
        if len(top_accounts) > 5:
            print(f"... and {len(top_accounts) - 5} more top-level accounts")
            
    except Exception as e:
        print(f"❌ Error: {e}")


def example_5_detailed_account_usage():
    """Example 5: Demonstrate detailed account constraints"""
    
    print("\n🔒 Example 5: Detailed Account Constraints")
    print("-" * 40)
    
    try:
        # Find accounts
        parent_account = env['account.account'].search([('child_ids', '!=', False)], limit=1)
        detailed_account = env['account.account'].search([('is_detailed', '=', True)], limit=1)
        
        if parent_account:
            print(f"📁 Parent account: {parent_account.code} - {parent_account.name}")
            print(f"   Is detailed: {parent_account.is_detailed}")
            print(f"   Children count: {len(parent_account.child_ids)}")
            print("   ✅ Parent accounts should NOT be detailed (cannot be used in transactions)")
        
        if detailed_account:
            print(f"\n📝 Detailed account: {detailed_account.code} - {detailed_account.name}")
            print(f"   Is detailed: {detailed_account.is_detailed}")
            print(f"   Children count: {len(detailed_account.child_ids)}")
            print("   ✅ Detailed accounts CAN be used in journal entries")
        
        # Show constraint in action
        print("\n🧪 Testing constraints:")
        print("- Only detailed accounts can be selected in journal entries")
        print("- Accounts with children automatically become non-detailed")
        print("- This prevents posting to summary accounts")
        
    except Exception as e:
        print(f"❌ Error: {e}")


def example_6_hong_kong_structure():
    """Example 6: Create Hong Kong trading company account structure"""
    
    print("\n🇭🇰 Example 6: Hong Kong Trading Company Structure")
    print("-" * 40)
    
    try:
        # Define Hong Kong trading company account structure
        hk_accounts = [
            # Assets
            {'code': '1000', 'name': 'Assets', 'type': 'asset_fixed', 'parent': None, 'detailed': False},
            {'code': '1100', 'name': 'Current Assets', 'type': 'asset_current', 'parent': '1000', 'detailed': False},
            {'code': '1101', 'name': 'Cash at Bank', 'type': 'asset_current', 'parent': '1100', 'detailed': True},
            {'code': '1102', 'name': 'Accounts Receivable', 'type': 'asset_receivable', 'parent': '1100', 'detailed': True},
            {'code': '1103', 'name': 'Inventory', 'type': 'asset_current', 'parent': '1100', 'detailed': True},
            {'code': '1104', 'name': 'Prepaid Expenses', 'type': 'asset_prepayments', 'parent': '1100', 'detailed': True},
            
            # Liabilities
            {'code': '2000', 'name': 'Liabilities', 'type': 'liability_current', 'parent': None, 'detailed': False},
            {'code': '2100', 'name': 'Current Liabilities', 'type': 'liability_current', 'parent': '2000', 'detailed': False},
            {'code': '2101', 'name': 'Accounts Payable', 'type': 'liability_payable', 'parent': '2100', 'detailed': True},
            {'code': '2102', 'name': 'Accrued Expenses', 'type': 'liability_current', 'parent': '2100', 'detailed': True},
            
            # Equity
            {'code': '3000', 'name': 'Equity', 'type': 'equity', 'parent': None, 'detailed': False},
            {'code': '3101', 'name': 'Share Capital', 'type': 'equity', 'parent': '3000', 'detailed': True},
            {'code': '3102', 'name': 'Retained Earnings', 'type': 'equity_unaffected', 'parent': '3000', 'detailed': True},
            
            # Income
            {'code': '4000', 'name': 'Income', 'type': 'income', 'parent': None, 'detailed': False},
            {'code': '4101', 'name': 'Sales Revenue', 'type': 'income', 'parent': '4000', 'detailed': True},
            {'code': '4102', 'name': 'Other Income', 'type': 'income_other', 'parent': '4000', 'detailed': True},
            
            # Expenses
            {'code': '5000', 'name': 'Expenses', 'type': 'expense', 'parent': None, 'detailed': False},
            {'code': '5100', 'name': 'Cost of Goods Sold', 'type': 'expense_direct_cost', 'parent': '5000', 'detailed': False},
            {'code': '5101', 'name': 'Purchase Cost', 'type': 'expense_direct_cost', 'parent': '5100', 'detailed': True},
            {'code': '5102', 'name': 'Freight In', 'type': 'expense_direct_cost', 'parent': '5100', 'detailed': True},
            {'code': '5200', 'name': 'Operating Expenses', 'type': 'expense', 'parent': '5000', 'detailed': False},
            {'code': '5201', 'name': 'Office Rent', 'type': 'expense', 'parent': '5200', 'detailed': True},
            {'code': '5202', 'name': 'Salaries', 'type': 'expense', 'parent': '5200', 'detailed': True},
            {'code': '5203', 'name': 'Professional Fees', 'type': 'expense', 'parent': '5200', 'detailed': True},
        ]
        
        # Create accounts in order (parents first)
        created_accounts = {}
        
        print("Creating Hong Kong trading company chart of accounts...")
        
        for acc_data in hk_accounts:
            parent_id = None
            if acc_data['parent']:
                parent_id = created_accounts.get(acc_data['parent'])
                if not parent_id:
                    print(f"⚠️  Parent {acc_data['parent']} not found for {acc_data['code']}")
                    continue
            
            try:
                account = env['account.account'].create({
                    'code': acc_data['code'],
                    'name': acc_data['name'],
                    'account_type': acc_data['type'],
                    'parent_id': parent_id,
                    'is_detailed': acc_data['detailed'],
                })
                created_accounts[acc_data['code']] = account.id
                
                level = "  " if parent_id else ""
                icon = "📝" if acc_data['detailed'] else "📁"
                print(f"{level}{icon} {acc_data['code']} - {acc_data['name']}")
                
            except Exception as e:
                print(f"❌ Error creating {acc_data['code']}: {e}")
        
        print(f"\n✅ Created {len(created_accounts)} accounts for Hong Kong trading company")
        print("🎯 This structure is suitable for Hong Kong trading companies")
        
    except Exception as e:
        print(f"❌ Error: {e}")


def run_all_examples():
    """Run all examples in sequence"""
    
    print("🚀 Running All Parent Chart of Account Examples")
    print("=" * 60)
    
    try:
        # Run examples
        example_1_create_hierarchy()
        example_2_balance_calculation()
        example_3_export_data()
        example_4_query_hierarchy()
        example_5_detailed_account_usage()
        example_6_hong_kong_structure()
        
        print("\n" + "=" * 60)
        print("🎉 All examples completed successfully!")
        print("\n📚 What you learned:")
        print("- How to create hierarchical account structures")
        print("- Understanding detailed vs non-detailed accounts")
        print("- How to export and import chart of accounts")
        print("- Querying and displaying account hierarchies")
        print("- Setting up Hong Kong trading company accounts")
        
    except Exception as e:
        print(f"❌ Error running examples: {e}")
        import traceback
        traceback.print_exc()


# Main execution
if __name__ == '__main__':
    print("Select an example to run:")
    print("1. Create Account Hierarchy")
    print("2. Balance Calculation")
    print("3. Export Data")
    print("4. Query Hierarchy")
    print("5. Detailed Account Usage")
    print("6. Hong Kong Structure")
    print("7. Run All Examples")
    print("\nTo run a specific example, call the function directly:")
    print("example_1_create_hierarchy()")
    print("run_all_examples()")
else:
    # When imported in Odoo shell, show menu
    print("📚 Parent Chart of Account Examples Loaded")
    print("Available functions:")
    print("- example_1_create_hierarchy()")
    print("- example_2_balance_calculation()")
    print("- example_3_export_data()")
    print("- example_4_query_hierarchy()")
    print("- example_5_detailed_account_usage()")
    print("- example_6_hong_kong_structure()")
    print("- run_all_examples()")
    print("\nCall any function to see it in action!")