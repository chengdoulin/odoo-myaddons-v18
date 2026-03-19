# Parent Chart of Account

## Overview

The Parent Chart of Account module extends Odoo's chart of accounts to implement a direct parent-child relationship between accounts, similar to Chinese ERP systems like Kingdee K3 and用友U8. This allows financial users to manage accounts in a hierarchical structure where parent accounts display the total balance of all their child accounts.

**New in v1.1.0**: Added export/import functionality to easily replicate chart of accounts across different Odoo environments.

## Key Features

### 1. Hierarchical Account Structure
- Direct parent-child relationships between accounts
- Multiple levels of hierarchy support
- Automatic balance rollup from child to parent accounts
- Visual hierarchy display in account views

### 2. Detailed Account Control
- "Is Detailed Account" flag to control which accounts can be used in transactions
- Parent accounts automatically become non-detailed when they have children
- Only detailed accounts can be selected in journal entries

### 3. Export/Import Functionality ⭐ NEW
- Export complete chart of accounts from one environment
- Generate XML data files for automatic installation
- Preserve parent-child relationships and account properties
- Support for bulk deployment across multiple Odoo instances

### 4. Enhanced User Interface
- Parent Account field in account forms
- Child Accounts tab showing all sub-accounts
- Hierarchical balance display
- Filtering options for detailed/parent accounts

## Installation

### Basic Installation

1. Copy the `parent_chart_of_account` directory to your Odoo addons directory
2. Update the module list in Odoo
3. Install the "Parent Chart of Account" module

### Installation with Predefined Chart of Accounts

If you have a predefined chart of accounts data file:

1. Ensure the `data/chart_of_accounts_data.xml` file contains your account data
2. Install the module - all accounts will be created automatically
3. Verify the installation by checking the chart of accounts

## Usage Guide

### Setting Up Parent-Child Relationships

1. Go to **Accounting > Configuration > Chart of Accounts**
2. Edit an account
3. In the "Parent Account" field, select the parent account
4. Set "Is Detailed Account" appropriately:
   - ✅ Detailed: Can be used in journal entries
   - ❌ Non-detailed: Summary account, cannot be used in transactions
5. Save the account

### Exporting Chart of Accounts

#### Method 1: Using Export Wizard (Recommended)

1. Go to **Accounting > Configuration > Export Chart of Accounts**
2. Select the company to export
3. Click "Export Chart of Accounts"
4. Download the JSON file for backup
5. Click "Generate Module Data File" to create XML data file

#### Method 2: Using Script (Advanced)

1. Start Odoo shell: `python odoo-bin shell -d your_database`
2. Run: `exec(open('myaddons/parent_chart_of_account/tools/generate_chart_data.py').read())`
3. The script generates `data/chart_of_accounts_data.xml`

### Deploying to New Environments

1. Copy the module with generated data file to target environment
2. Install the module
3. All accounts will be created automatically with correct hierarchy

## Example Account Structure

```
1000 Assets (Parent, Non-detailed)
├── 1100 Current Assets (Parent, Non-detailed)
│   ├── 1101 Cash (Detailed)
│   ├── 1102 Bank Account (Detailed)
│   └── 1103 Accounts Receivable (Detailed)
├── 1200 Fixed Assets (Parent, Non-detailed)
│   ├── 1201 Equipment (Detailed)
│   └── 1202 Accumulated Depreciation (Detailed)
└── 1300 Other Assets (Parent, Non-detailed)
    └── 1301 Prepaid Expenses (Detailed)
```

### Balance Calculation Example

- If account 1101 (Cash) has balance: $10,000
- If account 1102 (Bank) has balance: $50,000  
- If account 1103 (A/R) has balance: $25,000
- Then account 1100 (Current Assets) shows: $85,000
- And account 1000 (Assets) shows total of all sub-accounts

## Technical Implementation

### Database Fields Added

- `parent_id`: Many2one reference to parent account
- `child_ids`: One2many list of child accounts  
- `is_detailed`: Boolean flag for transaction usage
- `child_count`: Computed count of child accounts
- `hierarchical_balance`: Computed balance including children
- `hierarchical_debit/credit`: Computed totals including children

### Key Methods

```python
def _compute_hierarchical_balance(self):
    """Compute balance including all child accounts"""
    
def _check_detailed_with_children(self):
    """Ensure parent accounts are not detailed"""
    
def action_view_child_accounts(self):
    """Open child accounts view"""
```

### Data Export Structure

The export functionality generates XML files with:
- Account records with all properties
- Parent-child relationship mappings
- Proper XML ID references for installation
- Backup JSON files for verification

## File Structure

```
parent_chart_of_account/
├── __init__.py
├── __manifest__.py
├── data/
│   └── chart_of_accounts_data.xml      # Account data (generated)
├── models/
│   ├── __init__.py
│   └── account_account.py              # Account model extensions
├── security/
│   └── ir.model.access.csv             # Access rights
├── tools/
│   ├── export_chart_data.py            # Full export script
│   └── generate_chart_data.py          # Simple generation script
├── views/
│   ├── account_account_views.xml       # Account form/list views
│   └── chart_export_wizard_views.xml   # Export wizard views
├── wizard/
│   ├── __init__.py
│   └── chart_export_wizard.py          # Export wizard model
├── CHART_EXPORT_GUIDE.md              # Detailed usage guide
└── README.md                          # This file
```

## Use Cases

### 1. Hong Kong Trading Company Setup
Perfect for Hong Kong trading companies that need:
- Detailed asset categorization
- Proper expense account hierarchy  
- Revenue account structure
- Compliance with Hong Kong accounting standards

### 2. Multi-Environment Deployment
Ideal for organizations with:
- Multiple Odoo instances (dev/staging/production)
- Standardized chart of accounts across subsidiaries
- Need for consistent financial reporting structure

### 3. ERP Migration
Helpful when:
- Migrating from other ERP systems
- Need to preserve existing account hierarchy
- Want to maintain familiar account structure

## Best Practices

### Account Numbering
- Use consistent numbering scheme (e.g., 1000, 1100, 1101, 1102)
- Leave gaps for future accounts (1100, 1200, 1300)
- Group related accounts under same parent

### Hierarchy Design
- Limit depth to 3-4 levels for performance
- Keep parent accounts as summary-only (non-detailed)
- Use detailed accounts for actual transactions

### Data Management
- Export chart before major changes
- Test imports in staging environment first
- Keep backup JSON files for reference
- Document custom account purposes

## Troubleshooting

### Common Issues

1. **Circular Reference Error**
   - Check that no account is set as its own parent
   - Verify parent-child chains don't loop back

2. **Balance Not Updating**
   - Ensure transactions are posted
   - Check company settings match
   - Verify parent-child relationships

3. **Import Failures**
   - Check XML file syntax
   - Verify account codes don't conflict
   - Ensure proper XML ID references

### Performance Considerations

- Large hierarchies (1000+ accounts) may impact performance
- Consider indexing on parent_id field for large datasets
- Use computed fields sparingly in complex hierarchies

## Support and Maintenance

### Version Compatibility
- Built for Odoo 18.0
- Compatible with Community and Enterprise editions
- Follows Odoo development best practices

### Updates and Patches
- Check for module updates regularly
- Test updates in staging environment
- Backup data before major updates

## License

LGPL-3

## Author

Developed by Sander Lin to extend Odoo's chart of accounts functionality with hierarchical structures commonly used in Chinese and Hong Kong ERP systems.

For support or customization requests, please contact your Odoo implementation partner.
