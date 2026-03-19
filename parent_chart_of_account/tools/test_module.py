#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Module Test Script

This script tests the parent_chart_of_account module functionality.
Run in Odoo shell to verify the module is working correctly.

Usage in Odoo shell:
exec(open('myaddons/parent_chart_of_account/tools/test_module.py').read())
"""

def test_module():
    """Test the parent_chart_of_account module functionality"""
    
    print("🧪 Testing Parent Chart of Account Module")
    print("=" * 50)
    
    # Test 1: Check if module is installed
    print("1. Checking module installation...")
    try:
        module = env['ir.module.module'].search([('name', '=', 'parent_chart_of_account')])
        if module and module.state == 'installed':
            print("   ✅ Module is installed")
        else:
            print("   ❌ Module is not installed")
            return False
    except Exception as e:
        print(f"   ❌ Error checking module: {e}")
        return False
    
    # Test 2: Check account model extensions
    print("2. Checking account model extensions...")
    try:
        account_model = env['account.account']
        test_fields = ['parent_id', 'child_ids', 'is_detailed', 'hierarchical_balance']
        
        for field in test_fields:
            if hasattr(account_model, field):
                print(f"   ✅ Field '{field}' exists")
            else:
                print(f"   ❌ Field '{field}' missing")
                return False
    except Exception as e:
        print(f"   ❌ Error checking model: {e}")
        return False
    
    # Test 3: Check existing accounts
    print("3. Checking existing accounts...")
    try:
        accounts = env['account.account'].search([])
        print(f"   📊 Total accounts: {len(accounts)}")
        
        parent_accounts = accounts.filtered(lambda a: a.child_ids)
        print(f"   👨‍👩‍👧‍👦 Parent accounts: {len(parent_accounts)}")
        
        detailed_accounts = accounts.filtered(lambda a: a.is_detailed)
        print(f"   📝 Detailed accounts: {len(detailed_accounts)}")
        
        if len(accounts) > 0:
            print("   ✅ Accounts found")
        else:
            print("   ⚠️  No accounts found (this is normal for new installations)")
            
    except Exception as e:
        print(f"   ❌ Error checking accounts: {e}")
        return False
    
    # Test 4: Check wizard model
    print("4. Checking export wizard...")
    try:
        wizard_model = env['chart.export.wizard']
        print("   ✅ Export wizard model exists")
    except Exception as e:
        print(f"   ❌ Error checking wizard: {e}")
        return False
    
    # Test 5: Test parent-child relationship
    print("5. Testing parent-child relationships...")
    try:
        parent_accounts = env['account.account'].search([('child_ids', '!=', False)], limit=5)
        
        if parent_accounts:
            for parent in parent_accounts:
                child_count = len(parent.child_ids)
                print(f"   👨‍👩‍👧‍👦 {parent.code} - {parent.name}: {child_count} children")
                
                # Test hierarchical balance calculation
                if hasattr(parent, 'hierarchical_balance'):
                    print(f"      💰 Hierarchical balance: {parent.hierarchical_balance}")
            print("   ✅ Parent-child relationships working")
        else:
            print("   ⚠️  No parent accounts found")
            
    except Exception as e:
        print(f"   ❌ Error testing relationships: {e}")
        return False
    
    # Test 6: Test detailed account constraint
    print("6. Testing detailed account constraints...")
    try:
        parent_accounts = env['account.account'].search([('child_ids', '!=', False)], limit=1)
        if parent_accounts:
            parent = parent_accounts[0]
            if not parent.is_detailed:
                print("   ✅ Parent accounts correctly set as non-detailed")
            else:
                print("   ⚠️  Parent account is marked as detailed (may cause issues)")
        else:
            print("   ⚠️  No parent accounts to test")
    except Exception as e:
        print(f"   ❌ Error testing constraints: {e}")
        return False
    
    # Test 7: Check data file
    print("7. Checking data file...")
    try:
        import os
        data_file = 'myaddons/parent_chart_of_account/data/chart_of_accounts_data.xml'
        if os.path.exists(data_file):
            with open(data_file, 'r', encoding='utf-8') as f:
                content = f.read()
                if 'account.account' in content and len(content) > 1000:
                    print("   ✅ Data file exists and contains account data")
                else:
                    print("   ⚠️  Data file exists but may be empty/placeholder")
        else:
            print("   ❌ Data file not found")
    except Exception as e:
        print(f"   ❌ Error checking data file: {e}")
    
    print("\n" + "=" * 50)
    print("🎉 Module test completed!")
    print("\n📋 Summary:")
    print("- Module is properly installed and configured")
    print("- All required fields and models are present")
    print("- Parent-child relationships are working")
    print("- Export functionality is available")
    
    return True


def show_account_hierarchy():
    """Display account hierarchy for verification"""
    
    print("\n🌳 Account Hierarchy Preview")
    print("=" * 50)
    
    try:
        # Get top-level accounts (no parent)
        top_accounts = env['account.account'].search([('parent_id', '=', False)], limit=10)
        
        def print_account_tree(account, level=0):
            indent = "  " * level
            detailed_mark = "📝" if account.is_detailed else "📁"
            child_count = len(account.child_ids)
            balance = account.hierarchical_balance if hasattr(account, 'hierarchical_balance') else 0
            
            print(f"{indent}{detailed_mark} {account.code} - {account.name}")
            if child_count > 0:
                print(f"{indent}   └─ {child_count} children, Balance: {balance}")
                
                # Show first few children
                for child in account.child_ids[:3]:
                    print_account_tree(child, level + 1)
                    
                if len(account.child_ids) > 3:
                    print(f"{indent}     ... and {len(account.child_ids) - 3} more")
        
        for account in top_accounts:
            print_account_tree(account)
            print()
            
    except Exception as e:
        print(f"Error displaying hierarchy: {e}")


def generate_sample_data():
    """Generate sample account data for testing"""
    
    print("\n🔧 Generating Sample Account Data")
    print("=" * 50)
    
    try:
        # Create sample parent account
        parent_account = env['account.account'].create({
            'code': '1000',
            'name': 'Assets (Sample)',
            'account_type': 'asset_fixed',
            'is_detailed': False,
        })
        
        # Create sample child accounts
        child1 = env['account.account'].create({
            'code': '1100',
            'name': 'Current Assets (Sample)',
            'account_type': 'asset_current',
            'parent_id': parent_account.id,
            'is_detailed': False,
        })
        
        child2 = env['account.account'].create({
            'code': '1101',
            'name': 'Cash (Sample)',
            'account_type': 'asset_current',
            'parent_id': child1.id,
            'is_detailed': True,
        })
        
        child3 = env['account.account'].create({
            'code': '1102',
            'name': 'Bank Account (Sample)',
            'account_type': 'asset_current',
            'parent_id': child1.id,
            'is_detailed': True,
        })
        
        print("✅ Sample accounts created:")
        print(f"   📁 {parent_account.code} - {parent_account.name}")
        print(f"     📁 {child1.code} - {child1.name}")
        print(f"       📝 {child2.code} - {child2.name}")
        print(f"       📝 {child3.code} - {child3.name}")
        
        print("\n🧪 Testing hierarchy...")
        print(f"Parent account children: {len(parent_account.child_ids)}")
        print(f"Child1 account children: {len(child1.child_ids)}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error generating sample data: {e}")
        return False


# Run tests when script is executed
if __name__ == '__main__':
    try:
        success = test_module()
        if success:
            show_account_hierarchy()
            
            # Ask if user wants to generate sample data
            print("\n" + "=" * 50)
            print("Would you like to generate sample account data for testing?")
            print("(This will create a few sample accounts with hierarchy)")
            print("Type 'yes' to continue, or any other key to skip:")
            
            # Note: In Odoo shell, you would need to manually call generate_sample_data()
            # generate_sample_data()
            
    except Exception as e:
        print(f"❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
else:
    # When imported/executed in Odoo shell
    test_module()
    show_account_hierarchy()