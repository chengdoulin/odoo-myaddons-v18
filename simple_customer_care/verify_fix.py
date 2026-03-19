#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Simple Customer Care 修复验证脚本 v2
专门检查 salesperson_id 字段引用问题

使用方法：
python verify_fix.py
"""

import os
import re
import sys

def check_xml_files():
    """检查XML文件中的字段引用"""
    print("🔍 检查XML文件中的字段引用...")
    
    xml_files = [
        'myaddons/simple_customer_care/views/res_partner_views.xml',
        'myaddons/simple_customer_care/views/visit_record_views.xml',
        'myaddons/simple_customer_care/views/reminder_views.xml',
        'myaddons/simple_customer_care/views/views_dynamic.xml'
    ]
    
    issues = []
    
    for xml_file in xml_files:
        if os.path.exists(xml_file):
            with open(xml_file, 'r', encoding='utf-8') as f:
                content = f.read()
                lines = content.split('\n')
                
                for i, line in enumerate(lines, 1):
                    # 查找 salesperson_id 引用，但排除 computed_salesperson_id
                    if 'salesperson_id' in line and 'computed_salesperson_id' not in line:
                        issues.append(f"{xml_file}:{i} - {line.strip()}")
    
    if issues:
        print("❌ 发现XML文件中的问题：")
        for issue in issues:
            print(f"   {issue}")
        return False
    else:
        print("✅ XML文件检查通过")
        return True

def check_python_files():
    """检查Python文件中的字段引用"""
    print("🔍 检查Python文件中的字段引用...")
    
    python_files = [
        'myaddons/simple_customer_care/models/res_partner.py',
        'myaddons/simple_customer_care/models/simple_model.py',
        'myaddons/simple_customer_care/models/customer_care_reminder.py',
        'myaddons/simple_customer_care/models/visit_record.py'
    ]
    
    issues = []
    
    for py_file in python_files:
        if os.path.exists(py_file):
            with open(py_file, 'r', encoding='utf-8') as f:
                content = f.read()
                lines = content.split('\n')
                
                for i, line in enumerate(lines, 1):
                    # 查找错误的 salesperson_id 引用
                    # 排除注释、字符串中的引用和 computed_salesperson_id
                    if ('salesperson_id' in line and 
                        'computed_salesperson_id' not in line and
                        not line.strip().startswith('#') and
                        not line.strip().startswith('"""') and
                        not line.strip().startswith("'")):
                        
                        # 进一步检查是否在字符串中
                        if ("'salesperson_id'" in line or 
                            '"salesperson_id"' in line or
                            'salesperson_id' in line):
                            issues.append(f"{py_file}:{i} - {line.strip()}")
    
    if issues:
        print("❌ 发现Python文件中的问题：")
        for issue in issues:
            print(f"   {issue}")
        return False
    else:
        print("✅ Python文件检查通过")
        return True

def check_field_definitions():
    """检查字段定义是否正确"""
    print("🔍 检查字段定义...")
    
    partner_file = 'myaddons/simple_customer_care/models/res_partner.py'
    
    if not os.path.exists(partner_file):
        print(f"❌ 文件不存在: {partner_file}")
        return False
    
    with open(partner_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 检查必要的字段定义
    required_fields = [
        'team_id = fields.Many2one',
        'computed_salesperson_id = fields.Many2one',
        '_compute_salesperson_from_team'
    ]
    
    missing_fields = []
    for field in required_fields:
        if field not in content:
            missing_fields.append(field)
    
    if missing_fields:
        print("❌ 缺少必要的字段定义：")
        for field in missing_fields:
            print(f"   {field}")
        return False
    else:
        print("✅ 字段定义检查通过")
        return True

def check_domain_references():
    """检查domain中的字段引用"""
    print("🔍 检查domain中的字段引用...")
    
    xml_files = [
        'myaddons/simple_customer_care/views/res_partner_views.xml',
        'myaddons/simple_customer_care/views/visit_record_views.xml',
        'myaddons/simple_customer_care/views/reminder_views.xml'
    ]
    
    issues = []
    
    for xml_file in xml_files:
        if os.path.exists(xml_file):
            with open(xml_file, 'r', encoding='utf-8') as f:
                content = f.read()
                
                # 查找domain中的salesperson_id引用
                domain_pattern = r'domain="[^"]*salesperson_id[^"]*"'
                matches = re.finditer(domain_pattern, content)
                
                for match in matches:
                    # 找到匹配的行号
                    lines_before = content[:match.start()].count('\n')
                    line_num = lines_before + 1
                    issues.append(f"{xml_file}:{line_num} - {match.group()}")
    
    if issues:
        print("❌ 发现domain中的问题：")
        for issue in issues:
            print(f"   {issue}")
        return False
    else:
        print("✅ Domain引用检查通过")
        return True

def main():
    """主函数"""
    print("=" * 60)
    print("🔧 Simple Customer Care 修复验证脚本 v2")
    print("=" * 60)
    
    # 检查是否在正确目录
    if not os.path.exists('odoo-bin'):
        print("❌ 错误：请在Odoo根目录下运行此脚本")
        sys.exit(1)
    
    if not os.path.exists('myaddons/simple_customer_care/__manifest__.py'):
        print("❌ 错误：找不到simple_customer_care模块")
        sys.exit(1)
    
    # 运行检查
    checks = [
        ("XML文件检查", check_xml_files),
        ("Python文件检查", check_python_files),
        ("字段定义检查", check_field_definitions),
        ("Domain引用检查", check_domain_references),
    ]
    
    passed = 0
    total = len(checks)
    
    for check_name, check_func in checks:
        print(f"\n📋 {check_name}")
        if check_func():
            passed += 1
        print()
    
    # 结果总结
    print("=" * 60)
    print(f"📊 检查结果: {passed}/{total} 通过")
    
    if passed == total:
        print("🎉 所有检查通过！可以安全升级模块了！")
        print("\n🚀 升级命令：")
        print("python odoo-bin -u simple_customer_care -d your_database --stop-after-init")
        sys.exit(0)
    else:
        print("💥 发现问题，请修复后再次运行检查")
        sys.exit(1)

if __name__ == '__main__':
    main()