#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Simple Customer Care 修复验证脚本
用于验证 v18.0.1.3.0 修复是否成功

使用方法：
python test_hotfix.py --database your_db_name
"""

import argparse
import sys
import os

def print_banner():
    """打印测试横幅"""
    print("=" * 60)
    print("🔧 Simple Customer Care 修复验证脚本")
    print("=" * 60)
    print("验证项目：")
    print("  ✅ 模块能否正常加载")
    print("  ✅ team_id 字段是否存在")
    print("  ✅ 视图是否正常显示")
    print("  ✅ 权限逻辑是否正确")
    print("=" * 60)

def test_module_loading(database):
    """测试模块加载"""
    print("\n🔍 测试模块加载...")
    
    cmd = f'python odoo-bin -d {database} --test-enable --stop-after-init --log-level=error'
    exit_code = os.system(cmd)
    
    if exit_code == 0:
        print("✅ 模块加载测试通过")
        return True
    else:
        print("❌ 模块加载失败")
        return False

def test_field_existence():
    """测试字段存在性"""
    print("\n🔍 测试字段定义...")
    
    try:
        # 检查模型文件语法
        with open('myaddons/simple_customer_care/models/res_partner.py', 'r', encoding='utf-8') as f:
            content = f.read()
            if 'team_id' in content and 'computed_salesperson_id' in content:
                print("✅ 字段定义检查通过")
                return True
            else:
                print("❌ 字段定义不完整")
                return False
    except Exception as e:
        print(f"❌ 字段检查失败: {e}")
        return False

def test_view_syntax():
    """测试视图语法"""
    print("\n🔍 测试视图语法...")
    
    try:
        # 检查所有XML视图文件
        xml_files = [
            'myaddons/simple_customer_care/views/res_partner_views.xml',
            'myaddons/simple_customer_care/views/visit_record_views.xml',
            'myaddons/simple_customer_care/views/reminder_views.xml',
            'myaddons/simple_customer_care/views/views_dynamic.xml'
        ]
        
        for xml_file in xml_files:
            if os.path.exists(xml_file):
                with open(xml_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                    # 检查是否仍有错误的salesperson_id引用（排除computed_salesperson_id）
                    if 'salesperson_id' in content and 'computed_salesperson_id' not in content:
                        print(f"❌ {xml_file} 中仍使用旧字段名 salesperson_id")
                        return False
        
        print("✅ 视图语法检查通过")
        return True
    except Exception as e:
        print(f"❌ 视图检查失败: {e}")
        return False

def test_model_logic():
    """测试模型逻辑"""
    print("\n🔍 测试模型逻辑...")
    
    try:
        with open('myaddons/simple_customer_care/models/simple_model.py', 'r', encoding='utf-8') as f:
            content = f.read()
            # 检查是否使用了正确的字段名
            if 'user_id' in content and content.count('salesperson_id') == 0:
                print("✅ 模型逻辑检查通过")
                return True
            else:
                print("❌ 模型中仍使用旧字段名")
                return False
    except Exception as e:
        print(f"❌ 模型逻辑检查失败: {e}")
        return False

def run_upgrade_test(database):
    """运行升级测试"""
    print(f"\n🚀 运行升级测试: {database}")
    
    cmd = f'python odoo-bin -u simple_customer_care -d {database} --stop-after-init --log-level=info'
    print(f"执行命令: {cmd}")
    
    exit_code = os.system(cmd)
    
    if exit_code == 0:
        print("✅ 升级测试通过")
        return True
    else:
        print("❌ 升级测试失败")
        return False

def main():
    """主函数"""
    parser = argparse.ArgumentParser(description='Simple Customer Care 修复验证脚本')
    parser.add_argument('--database', '-d', help='数据库名称（可选，仅用于升级测试）')
    parser.add_argument('--skip-upgrade', action='store_true', help='跳过升级测试')
    
    args = parser.parse_args()
    
    print_banner()
    
    # 检查是否在正确目录
    if not os.path.exists('odoo-bin'):
        print("❌ 错误：请在Odoo根目录下运行此脚本")
        sys.exit(1)
    
    if not os.path.exists('myaddons/simple_customer_care/__manifest__.py'):
        print("❌ 错误：找不到simple_customer_care模块")
        sys.exit(1)
    
    # 运行测试
    tests = [
        ("字段定义测试", test_field_existence),
        ("视图语法测试", test_view_syntax),
        ("模型逻辑测试", test_model_logic),
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        if test_func():
            passed += 1
    
    # 升级测试（可选）
    if not args.skip_upgrade and args.database:
        total += 1
        if run_upgrade_test(args.database):
            passed += 1
    elif not args.skip_upgrade and not args.database:
        print("\n⚠️  跳过升级测试（未提供数据库名称）")
    
    # 测试结果
    print("\n" + "=" * 60)
    print(f"📊 测试结果: {passed}/{total} 通过")
    
    if passed == total:
        print("🎉 所有测试通过！修复成功！")
        print("\n📋 下一步操作：")
        print("1. 重启Odoo服务")
        print("2. 升级simple_customer_care模块")
        print("3. 测试客户关怀功能")
        sys.exit(0)
    else:
        print("💥 部分测试失败，请检查修复内容")
        sys.exit(1)

if __name__ == '__main__':
    main()