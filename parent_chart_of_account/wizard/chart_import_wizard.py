# -*- coding: utf-8 -*-
import json
import base64
from odoo import api, fields, models, _
from odoo.exceptions import UserError


class ChartImportWizard(models.TransientModel):
    _name = 'chart.import.wizard'
    _description = 'Chart of Accounts Import Wizard'

    company_id = fields.Many2one(
        'res.company',
        string='Company',
        required=True,
        default=lambda self: self.env.company
    )
    
    import_mode = fields.Selection([
        ('skip', 'Skip Existing - Only create new accounts (Safe)'),
        ('update', 'Update Existing - Update existing accounts and create new ones'),
        ('merge', 'Smart Merge - Intelligently merge account data')
    ], string='Import Mode', default='skip', required=True)
    
    json_file = fields.Binary(
        string='JSON Data File',
        help='Upload the JSON export file from your source environment'
    )
    
    json_filename = fields.Char(string='Filename')
    
    state = fields.Selection([
        ('upload', 'Upload File'),
        ('analyze', 'Analyze Data'),
        ('import', 'Import Complete')
    ], default='upload')
    
    # Analysis results
    total_accounts = fields.Integer(string='Total Accounts in File', readonly=True)
    existing_accounts = fields.Integer(string='Existing Accounts', readonly=True)
    new_accounts = fields.Integer(string='New Accounts to Create', readonly=True)
    conflicts = fields.Integer(string='Conflicting Accounts', readonly=True)
    
    analysis_summary = fields.Text(string='Analysis Summary', readonly=True)
    import_log = fields.Text(string='Import Log', readonly=True)

    def action_analyze_file(self):
        """分析上传的JSON文件"""
        self.ensure_one()
        
        if not self.json_file:
            raise UserError(_('Please upload a JSON file first.'))
        
        try:
            # 解码JSON文件
            json_data = base64.b64decode(self.json_file).decode('utf-8')
            data = json.loads(json_data)
            
            accounts_data = data.get('accounts', [])
            if not accounts_data:
                raise UserError(_('No account data found in the JSON file.'))
            
            # 分析现有科目
            existing_codes = set()
            existing_accounts = self.env['account.account'].search([
                ('company_ids', 'in', self.company_id.ids)
            ])
            
            for acc in existing_accounts:
                existing_codes.add(acc.code)
            
            # 分析冲突
            conflicts = []
            new_accounts = []
            
            for account in accounts_data:
                if account['code'] in existing_codes:
                    conflicts.append(account)
                else:
                    new_accounts.append(account)
            
            # 更新分析结果
            self.write({
                'total_accounts': len(accounts_data),
                'existing_accounts': len(existing_accounts),
                'new_accounts': len(new_accounts),
                'conflicts': len(conflicts),
                'state': 'analyze',
                'analysis_summary': self._generate_analysis_summary(
                    len(accounts_data), len(new_accounts), len(conflicts), data.get('company_name', 'Unknown')
                )
            })
            
            return {
                'type': 'ir.actions.act_window',
                'res_model': 'chart.import.wizard',
                'res_id': self.id,
                'view_mode': 'form',
                'target': 'new',
            }
            
        except json.JSONDecodeError:
            raise UserError(_('Invalid JSON file format.'))
        except Exception as e:
            raise UserError(_('Error analyzing file: %s') % str(e))

    def action_import_accounts(self):
        """执行科目导入"""
        self.ensure_one()
        
        if not self.json_file:
            raise UserError(_('Please upload and analyze a JSON file first.'))
        
        try:
            # 解码JSON文件
            json_data = base64.b64decode(self.json_file).decode('utf-8')
            data = json.loads(json_data)
            accounts_data = data.get('accounts', [])
            
            # 执行导入
            import_result = self._import_accounts(accounts_data)
            
            # 更新状态
            self.write({
                'state': 'import',
                'import_log': import_result['log']
            })
            
            return {
                'type': 'ir.actions.act_window',
                'res_model': 'chart.import.wizard',
                'res_id': self.id,
                'view_mode': 'form',
                'target': 'new',
            }
            
        except Exception as e:
            raise UserError(_('Error importing accounts: %s') % str(e))

    def _generate_analysis_summary(self, total, new, conflicts, company_name):
        """生成分析摘要"""
        summary = f"""
Analysis Results for {company_name}:

📊 Total accounts in file: {total}
✅ New accounts to create: {new}
⚠️  Conflicting accounts: {conflicts}

Import Mode: {dict(self._fields['import_mode'].selection)[self.import_mode]}

What will happen:
"""
        
        if self.import_mode == 'skip':
            summary += f"- {new} new accounts will be created\n"
            summary += f"- {conflicts} existing accounts will be skipped\n"
            summary += "- No existing accounts will be modified (Safe mode)"
            
        elif self.import_mode == 'update':
            summary += f"- {new} new accounts will be created\n"
            summary += f"- {conflicts} existing accounts will be updated\n"
            summary += "- Existing account properties may be changed"
            
        elif self.import_mode == 'merge':
            summary += f"- {new} new accounts will be created\n"
            summary += f"- {conflicts} existing accounts will be intelligently merged\n"
            summary += "- Only missing properties will be added to existing accounts"
        
        return summary

    def _import_accounts(self, accounts_data):
        """执行实际的科目导入"""
        log = []
        created_count = 0
        updated_count = 0
        skipped_count = 0
        error_count = 0
        
        # 获取现有科目映射
        existing_accounts = self.env['account.account'].search([
            ('company_ids', 'in', self.company_id.ids)
        ])
        existing_codes = {acc.code: acc for acc in existing_accounts}
        
        # 创建科目代码到父代码的映射
        code_to_parent = {}
        for account in accounts_data:
            if account.get('parent_code'):
                code_to_parent[account['code']] = account['parent_code']
        
        log.append(f"开始导入 {len(accounts_data)} 个科目...")
        
        # 第一阶段：创建/更新科目（不设置父子关系）
        created_accounts = {}
        
        for account_data in accounts_data:
            try:
                code = account_data['code']
                
                if code in existing_codes:
                    # 处理现有科目
                    if self.import_mode == 'skip':
                        log.append(f"跳过现有科目: {code} - {account_data['name']}")
                        skipped_count += 1
                        continue
                    elif self.import_mode in ['update', 'merge']:
                        # 更新现有科目
                        existing_account = existing_codes[code]
                        update_vals = self._prepare_account_values(account_data, update_mode=True)
                        
                        if self.import_mode == 'merge':
                            # 智能合并：只更新空字段
                            filtered_vals = {}
                            for key, value in update_vals.items():
                                if key == 'name' and not existing_account.name:
                                    filtered_vals[key] = value
                                elif key == 'is_detailed' and value != existing_account.is_detailed:
                                    filtered_vals[key] = value
                                elif key not in ['code']:  # 不更新代码
                                    if not getattr(existing_account, key, None):
                                        filtered_vals[key] = value
                            update_vals = filtered_vals
                        
                        if update_vals:
                            existing_account.write(update_vals)
                            log.append(f"更新科目: {code} - {account_data['name']}")
                            updated_count += 1
                        else:
                            log.append(f"科目无需更新: {code} - {account_data['name']}")
                            skipped_count += 1
                        
                        created_accounts[code] = existing_account
                else:
                    # 创建新科目
                    account_vals = self._prepare_account_values(account_data)
                    account_vals['company_ids'] = [(6, 0, [self.company_id.id])]
                    
                    new_account = self.env['account.account'].create(account_vals)
                    created_accounts[code] = new_account
                    
                    log.append(f"创建新科目: {code} - {account_data['name']}")
                    created_count += 1
                    
            except Exception as e:
                log.append(f"错误处理科目 {account_data.get('code', 'Unknown')}: {str(e)}")
                error_count += 1
        
        # 第二阶段：设置父子关系
        log.append("\n设置父子关系...")
        relationship_count = 0
        
        for account_data in accounts_data:
            try:
                code = account_data['code']
                parent_code = account_data.get('parent_code')
                
                if not parent_code:
                    continue
                
                # 检查子科目和父科目是否都存在
                child_account = created_accounts.get(code) or existing_codes.get(code)
                parent_account = created_accounts.get(parent_code) or existing_codes.get(parent_code)
                
                if child_account and parent_account:
                    child_account.parent_id = parent_account.id
                    log.append(f"设置父子关系: {code} -> {parent_code}")
                    relationship_count += 1
                else:
                    if not parent_account:
                        log.append(f"警告: 父科目不存在 {parent_code} for {code}")
                    
            except Exception as e:
                log.append(f"错误设置关系 {code}: {str(e)}")
                error_count += 1
        
        # 生成最终报告
        log.append(f"\n导入完成!")
        log.append(f"✅ 创建新科目: {created_count}")
        log.append(f"🔄 更新科目: {updated_count}")
        log.append(f"⏭️  跳过科目: {skipped_count}")
        log.append(f"🔗 设置关系: {relationship_count}")
        log.append(f"❌ 错误: {error_count}")
        
        return {
            'log': '\n'.join(log),
            'created': created_count,
            'updated': updated_count,
            'skipped': skipped_count,
            'errors': error_count
        }

    def _prepare_account_values(self, account_data, update_mode=False):
        """准备科目数据"""
        vals = {
            'name': account_data['name'],
            'account_type': account_data['account_type'],
            'is_detailed': account_data['is_detailed'],
            'deprecated': account_data['deprecated'],
            'reconcile': account_data['reconcile'],
        }
        
        if not update_mode:
            vals['code'] = account_data['code']
        
        if account_data.get('note'):
            vals['note'] = account_data['note']
        
        # 处理货币
        if account_data.get('currency_id_name') and account_data['currency_id_name'] != 'HKD':
            currency = self.env['res.currency'].search([('name', '=', account_data['currency_id_name'])], limit=1)
            if currency:
                vals['currency_id'] = currency.id
        
        return vals