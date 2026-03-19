#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Smart XML Generator with Conflict Resolution

This script generates XML data with intelligent conflict resolution:
1. Skip existing accounts (safe mode)
2. Update existing accounts (merge mode)
3. Force overwrite (replace mode)

Usage in Odoo shell:
exec(open('myaddons/parent_chart_of_account/tools/smart_xml_generator.py').read())
"""

import json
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


def analyze_existing_accounts():
    """分析现有的会计科目"""
    
    print("🔍 分析现有会计科目...")
    
    try:
        existing_accounts = env['account.account'].search([])
        existing_codes = {acc.code: acc for acc in existing_accounts}
        
        print(f"📊 发现 {len(existing_accounts)} 个现有科目")
        
        return existing_codes
        
    except Exception as e:
        print(f"❌ 分析现有科目时出错: {e}")
        return {}


def load_json_data(json_file_path):
    """加载JSON数据"""
    
    try:
        with open(json_file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        accounts = data.get('accounts', [])
        company_name = data.get('company_name', 'Unknown Company')
        
        print(f"📁 从 {company_name} 加载了 {len(accounts)} 个科目")
        
        return accounts, company_name
        
    except Exception as e:
        print(f"❌ 加载JSON数据时出错: {e}")
        return [], "Unknown"


def generate_smart_xml(mode='skip', json_file_path=None):
    """
    生成智能XML数据文件
    
    mode选项:
    - 'skip': 跳过现有科目（安全模式）
    - 'update': 更新现有科目（合并模式）
    - 'force': 强制覆盖（替换模式）
    """
    
    print(f"🚀 开始生成智能XML数据文件 (模式: {mode})")
    print("=" * 50)
    
    # 分析现有科目
    existing_codes = analyze_existing_accounts()
    
    # 加载JSON数据
    if not json_file_path:
        json_file_path = 'myaddons/parent_chart_of_account/data/chart_of_accounts_data_json_backup.json'
    
    accounts, company_name = load_json_data(json_file_path)
    
    if not accounts:
        print("❌ 没有找到科目数据")
        return False
    
    # 分析冲突
    conflicts = []
    new_accounts = []
    updates = []
    
    for account in accounts:
        code = account['code']
        if code in existing_codes:
            conflicts.append(account)
            if mode in ['update', 'force']:
                updates.append(account)
        else:
            new_accounts.append(account)
    
    print(f"📊 数据分析结果:")
    print(f"   - 新科目: {len(new_accounts)}")
    print(f"   - 冲突科目: {len(conflicts)}")
    print(f"   - 将更新: {len(updates)}")
    
    # 根据模式处理
    if mode == 'skip':
        accounts_to_create = new_accounts
        print(f"⚠️  跳过模式: 将跳过 {len(conflicts)} 个冲突科目")
    elif mode == 'update':
        accounts_to_create = new_accounts + updates
        print(f"🔄 更新模式: 将创建 {len(new_accounts)} 个新科目，更新 {len(updates)} 个现有科目")
    elif mode == 'force':
        accounts_to_create = accounts
        print(f"💪 强制模式: 将处理所有 {len(accounts)} 个科目")
    else:
        print(f"❌ 未知模式: {mode}")
        return False
    
    if not accounts_to_create:
        print("⚠️  没有科目需要处理")
        return False
    
    # 生成XML内容
    xml_content = generate_xml_content(accounts_to_create, company_name, mode, existing_codes)
    
    # 保存文件
    output_file = f'myaddons/parent_chart_of_account/data/chart_of_accounts_data_{mode}.xml'
    
    try:
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(xml_content)
        
        print(f"✅ XML文件已生成: {output_file}")
        
        # 如果是默认文件，也更新主文件
        if mode == 'skip':
            main_file = 'myaddons/parent_chart_of_account/data/chart_of_accounts_data.xml'
            with open(main_file, 'w', encoding='utf-8') as f:
                f.write(xml_content)
            print(f"✅ 主数据文件已更新: {main_file}")
        
        return True
        
    except Exception as e:
        print(f"❌ 保存XML文件时出错: {e}")
        return False


def generate_xml_content(accounts, company_name, mode, existing_codes):
    """生成XML内容"""
    
    # 创建科目代码到父代码的映射
    code_to_parent = {}
    for account in accounts:
        if account.get('parent_code'):
            code_to_parent[account['code']] = account['parent_code']
    
    # 生成XML头部
    xml_content = f'''<?xml version="1.0" encoding="utf-8"?>
<odoo>
    <!-- 
    Chart of Accounts Data for {company_name}
    Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
    Mode: {mode}
    Total accounts: {len(accounts)}
    
    This file contains the chart of accounts with intelligent conflict resolution:
    - New accounts will be created
    - Existing accounts handled according to mode: {mode}
    -->
    <data noupdate="0">
'''
    
    # 第一阶段：创建/更新科目（不设置父子关系）
    print("🏗️  生成科目记录...")
    for i, account in enumerate(accounts, 1):
        if i % 50 == 0:
            print(f"   处理科目 {i}/{len(accounts)}")
        
        code = account['code']
        xml_id = f"account_{code.replace('.', '_').replace('-', '_').replace('/', '_').replace(' ', '_').replace('(', '').replace(')', '')}"
        
        # 检查是否为现有科目
        is_existing = code in existing_codes
        
        if mode == 'skip' and is_existing:
            continue  # 跳过现有科目
        
        # 生成科目记录
        xml_content += f'''
        <!-- Account: {code} - {account['name']} {'(UPDATE)' if is_existing else '(NEW)'} -->
        <record id="{xml_id}" model="account.account">'''
        
        # 对于现有科目，使用search查找
        if is_existing and mode in ['update', 'force']:
            xml_content += f'''
            <field name="code" search="[('code', '=', '{escape_xml(code)}')]">{escape_xml(code)}</field>'''
        else:
            xml_content += f'''
            <field name="code">{escape_xml(code)}</field>'''
        
        xml_content += f'''
            <field name="name">{escape_xml(account['name'])}</field>
            <field name="account_type">{account['account_type']}</field>
            <field name="is_detailed" eval="{account['is_detailed']}"/>
            <field name="deprecated" eval="{account['deprecated']}"/>
            <field name="reconcile" eval="{account['reconcile']}"/>'''
        
        if account.get('note'):
            xml_content += f'''
            <field name="note">{escape_xml(account['note'])}</field>'''
        
        # 处理组引用
        if account.get('group_id_name'):
            group_ref = get_group_reference(account['group_id_name'])
            if group_ref:
                xml_content += f'''
            <field name="group_id" ref="{group_ref}"/>'''
        
        # 处理货币引用
        if account.get('currency_id_name') and account['currency_id_name'] != 'HKD':
            xml_content += f'''
            <field name="currency_id" ref="base.{account['currency_id_name']}"/>'''
        
        xml_content += '''
        </record>'''
    
    # 第二阶段：设置父子关系
    print("🔗 设置父子关系...")
    parent_updates = []
    
    for account in accounts:
        if not account.get('parent_code'):
            continue
            
        code = account['code']
        parent_code = account['parent_code']
        
        # 如果是跳过模式且科目已存在，跳过关系设置
        if mode == 'skip' and code in existing_codes:
            continue
        
        # 检查父科目是否存在（在导入数据中或现有数据中）
        parent_exists = (parent_code in existing_codes or 
                        any(acc['code'] == parent_code for acc in accounts))
        
        if not parent_exists:
            print(f"⚠️  警告: 科目 {code} 的父科目 {parent_code} 不存在，跳过关系设置")
            continue
        
        child_xml_id = f"account_{code.replace('.', '_').replace('-', '_').replace('/', '_').replace(' ', '_').replace('(', '').replace(')', '')}"
        parent_xml_id = f"account_{parent_code.replace('.', '_').replace('-', '_').replace('/', '_').replace(' ', '_').replace('(', '').replace(')', '')}"
        
        parent_updates.append(f'''
        <!-- Set parent for {code} -->
        <record id="{child_xml_id}" model="account.account">
            <field name="parent_id" ref="{parent_xml_id}"/>
        </record>''')
    
    # 添加父子关系到XML
    if parent_updates:
        xml_content += '''
        
        <!-- Parent-Child Relationships -->'''
        xml_content += ''.join(parent_updates)
    
    xml_content += '''
    </data>
</odoo>'''
    
    print(f"📊 XML生成完成:")
    print(f"   - 科目记录: {len(accounts)}")
    print(f"   - 父子关系: {len(parent_updates)}")
    
    return xml_content


def main():
    """主函数 - 提供交互式选择"""
    
    print("🎯 智能会计科目导入工具")
    print("=" * 40)
    print("请选择处理模式:")
    print("1. 跳过模式 (skip) - 跳过现有科目，只创建新科目 [推荐]")
    print("2. 更新模式 (update) - 更新现有科目，创建新科目")
    print("3. 强制模式 (force) - 强制处理所有科目")
    print()
    
    # 在Odoo shell中，我们默认使用跳过模式
    mode = 'skip'
    print(f"使用默认模式: {mode}")
    
    success = generate_smart_xml(mode)
    
    if success:
        print("\n🎉 XML文件生成成功！")
        print("\n📋 下一步:")
        print("1. 检查生成的XML文件")
        print("2. 安装/升级模块")
        print("3. 验证科目创建结果")
    else:
        print("\n❌ XML文件生成失败！")


# 运行主函数
if __name__ == '__main__':
    try:
        main()
    except Exception as e:
        print(f"❌ 执行出错: {e}")
        import traceback
        traceback.print_exc()
else:
    # 当在Odoo shell中导入时
    print("🔧 智能XML生成工具已加载")
    print("可用函数:")
    print("- generate_smart_xml('skip')  # 跳过现有科目")
    print("- generate_smart_xml('update')  # 更新现有科目") 
    print("- generate_smart_xml('force')  # 强制覆盖")
    print("- main()  # 交互式运行")