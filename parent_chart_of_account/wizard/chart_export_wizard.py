# -*- coding: utf-8 -*-
import json
import base64
from odoo import api, fields, models, _
from odoo.exceptions import UserError


class ChartExportWizard(models.TransientModel):
    _name = 'chart.export.wizard'
    _description = 'Chart of Accounts Export Wizard'

    company_id = fields.Many2one(
        'res.company',
        string='Company',
        required=True,
        default=lambda self: self.env.company
    )
    export_file = fields.Binary(
        string='Export File',
        readonly=True
    )
    export_filename = fields.Char(
        string='Export Filename',
        readonly=True
    )
    state = fields.Selection([
        ('draft', 'Draft'),
        ('exported', 'Exported')
    ], default='draft')

    def action_export_chart(self):
        """Export chart of accounts data"""
        self.ensure_one()
        
        # Get all accounts for the selected company
        accounts = self.env['account.account'].search([
            ('company_ids', 'in', self.company_id.ids)
        ], order='code')
        
        if not accounts:
            raise UserError(_('No accounts found for the selected company.'))
        
        # Prepare export data
        export_data = {
            'company_name': self.company_id.name,
            'export_date': fields.Datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'total_accounts': len(accounts),
            'accounts': []
        }
        
        # Create a mapping of account IDs to codes for parent reference
        account_id_to_code = {acc.id: acc.code for acc in accounts}
        
        # Export account data
        for account in accounts:
            account_data = {
                'code': account.code,
                'name': account.name,
                'account_type': account.account_type,
                'parent_code': account_id_to_code.get(account.parent_id.id) if account.parent_id else None,
                'is_detailed': account.is_detailed,
                'deprecated': account.deprecated,
                'reconcile': account.reconcile,
                'tax_ids': [(6, 0, account.tax_ids.ids)] if account.tax_ids else None,
                'note': account.note or '',
                'group_id_name': account.group_id.name if account.group_id else None,
                'currency_id_name': account.currency_id.name if account.currency_id else None,
            }
            export_data['accounts'].append(account_data)
        
        # Convert to JSON
        json_data = json.dumps(export_data, indent=2, ensure_ascii=False)
        
        # Create file
        filename = f'chart_of_accounts_{self.company_id.name}_{fields.Date.today()}.json'
        file_content = base64.b64encode(json_data.encode('utf-8'))
        
        # Update wizard
        self.write({
            'export_file': file_content,
            'export_filename': filename,
            'state': 'exported'
        })
        
        return {
            'type': 'ir.actions.act_window',
            'res_model': 'chart.export.wizard',
            'res_id': self.id,
            'view_mode': 'form',
            'target': 'new',
        }

    def action_generate_data_file(self):
        """Generate data file for module installation"""
        self.ensure_one()
        
        if self.state != 'exported':
            raise UserError(_('Please export the chart first.'))
        
        # Get all accounts for the selected company
        accounts = self.env['account.account'].search([
            ('company_ids', 'in', self.company_id.ids)
        ], order='code')
        
        # Create a mapping of account IDs to codes for parent reference
        account_id_to_code = {acc.id: acc.code for acc in accounts}
        
        # Generate XML data file content
        xml_content = '''<?xml version="1.0" encoding="utf-8"?>
<odoo>
    <data noupdate="1">
'''
        
        # First pass: Create accounts without parent references
        for account in accounts:
            xml_content += f'''
        <record id="account_{account.code.replace('.', '_').replace('-', '_')}" model="account.account">
            <field name="code">{account.code}</field>
            <field name="name">{account.name}</field>
            <field name="account_type">{account.account_type}</field>
            <field name="is_detailed" eval="{account.is_detailed}"/>
            <field name="deprecated" eval="{account.deprecated}"/>
            <field name="reconcile" eval="{account.reconcile}"/>'''
            
            if account.note:
                xml_content += f'''
            <field name="note">{account.note}</field>'''
            
            if account.group_id:
                xml_content += f'''
            <field name="group_id" ref="account.{account.group_id.code_prefix_start}"/>'''
            
            if account.currency_id:
                xml_content += f'''
            <field name="currency_id" ref="base.{account.currency_id.name}"/>'''
            
            xml_content += '''
        </record>'''
        
        # Second pass: Update parent references
        for account in accounts:
            if account.parent_id:
                parent_code = account_id_to_code.get(account.parent_id.id)
                if parent_code:
                    xml_content += f'''
        <record id="account_{account.code.replace('.', '_').replace('-', '_')}_parent" model="account.account">
            <field name="code">{account.code}</field>
            <field name="parent_id" ref="account_{parent_code.replace('.', '_').replace('-', '_')}"/>
        </record>'''
        
        xml_content += '''
    </data>
</odoo>'''
        
        # Create the data file
        data_filename = 'data/chart_of_accounts_data.xml'
        file_content = base64.b64encode(xml_content.encode('utf-8'))
        
        return {
            'type': 'ir.actions.act_url',
            'url': '/web/content/?model=chart.export.wizard&id=%s&field=export_file&download=true&filename=%s' % (
                self.id, data_filename
            ),
            'target': 'self',
        }