# -*- coding: utf-8 -*-
from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class AccountAccount(models.Model):
    _inherit = 'account.account'

    parent_id = fields.Many2one(
        'account.account',
        string='Parent Account',
        ondelete='restrict',
        check_company=True,
        help='Select the parent account for this account'
    )
    is_detailed = fields.Boolean(
        string='Is Detailed Account',
        default=True,
        help='If checked, this account can be used in journal entries. Only detailed accounts can be selected for transactions.'
    )
    child_ids = fields.One2many(
        'account.account',
        'parent_id',
        string='Child Accounts',
        help='List of child accounts for this account'
    )
    child_count = fields.Integer(
        string='Child Count',
        compute='_compute_child_count',
        store=True
    )
    hierarchical_balance = fields.Float(
        string='Hierarchical Balance',
        compute='_compute_hierarchical_balance',
        store=True,
        recursive=True,
        help='Balance including all child accounts'
    )
    hierarchical_debit = fields.Float(
        string='Hierarchical Debit',
        compute='_compute_hierarchical_balance',
        store=True,
        recursive=True,
        help='Debit amount including all child accounts'
    )
    hierarchical_credit = fields.Float(
        string='Hierarchical Credit',
        compute='_compute_hierarchical_balance',
        store=True,
        recursive=True,
        help='Credit amount including all child accounts'
    )

    @api.depends('child_ids')
    def _compute_child_count(self):
        for account in self:
            account.child_count = len(account.child_ids)

    @api.constrains('parent_id')
    def _check_parent_not_circular(self):
        for account in self:
            if account.parent_id:
                if account.parent_id == account:
                    raise ValidationError(_('An account cannot be its own parent.'))
                # Check for circular references
                parent = account.parent_id
                while parent:
                    if parent == account:
                        raise ValidationError(_('Circular reference detected in account hierarchy.'))
                    parent = parent.parent_id
    
    @api.constrains('is_detailed', 'child_ids')
    def _check_detailed_with_children(self):
        for account in self:
            if account.child_count > 0 and account.is_detailed:
                raise ValidationError(_('An account with child accounts cannot be a detailed account.'))

    @api.depends_context('company')
    def _compute_current_balance(self):
        """Compute the current balance of an account including all child accounts."""
        # First, get all accounts in the hierarchy
        all_accounts = self.search([])
        
        # Create a mapping from account ID to its direct balance
        direct_balances = {}
        
        # Get direct balances for all accounts from journal items
        if all_accounts:
            # Get all journal items for these accounts
            journal_items = self.env['account.move.line'].read_group(
                domain=[
                    ('account_id', 'in', all_accounts.ids),
                    ('parent_state', '=', 'posted'),
                    ('company_id', '=', self.env.company.id),
                ],
                fields=['account_id', 'balance'],
                groupby=['account_id'],
            )
            
            # Fill the direct_balances dictionary
            for item in journal_items:
                direct_balances[item['account_id'][0]] = item['balance']
        
        # Add accounts with no journal items
        for account in all_accounts:
            if account.id not in direct_balances:
                direct_balances[account.id] = 0
        
        # Create a dictionary to store the total balances (including children)
        total_balances = {}
        
        # Helper function to compute total balance recursively
        def compute_total_balance(account_id):
            # Check if we've already computed this account's total balance
            if account_id in total_balances:
                return total_balances[account_id]
            
            # Start with direct balance
            total = direct_balances.get(account_id, 0)
            
            # Get the account and its children
            account = self.browse(account_id)
            
            # Add balances from all child accounts
            for child in account.child_ids:
                total += compute_total_balance(child.id)
            
            # Store the result
            total_balances[account_id] = total
            return total
        
        # Compute total balance for each account in self
        for account in self:
            account.current_balance = compute_total_balance(account.id)
    
    @api.depends('current_balance', 'child_ids.hierarchical_balance')
    def _compute_hierarchical_balance(self):
        for account in self:
            # Start with the account's own current balance
            total_balance = account.current_balance
            
            # Calculate own debit/credit from balance
            own_debit = 0
            own_credit = 0
            if total_balance > 0:
                own_debit = total_balance
            else:
                own_credit = abs(total_balance)
            
            total_debit = own_debit
            total_credit = own_credit
            
            # Add balances from all child accounts
            for child in account.child_ids:
                total_balance += child.hierarchical_balance
                total_debit += child.hierarchical_debit
                total_credit += child.hierarchical_credit
            
            # Update the account's hierarchical balances
            account.hierarchical_balance = total_balance
            account.hierarchical_debit = total_debit
            account.hierarchical_credit = total_credit

    def action_view_child_accounts(self):
        self.ensure_one()
        return {
            'name': _('Child Accounts'),
            'type': 'ir.actions.act_window',
            'res_model': 'account.account',
            'view_mode': 'list,form',
            'domain': [('parent_id', '=', self.id)],
            'target': 'current',
        }
