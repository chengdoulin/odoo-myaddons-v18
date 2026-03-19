#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Simple Customer Care 模块升级脚本 v18.0.1.3.0
用于协助从旧版本升级到新版本

使用方法：
python upgrade_to_v1.3.0.py --database your_db_name --config /path/to/odoo.conf
"""

import argparse
import sys
import os

def print_banner():
    """打印升级横幅"""
    print("=" * 60)
    print("🚀 Simple Customer Care 升级脚本 v18.0.1.3.0")
    print("=" * 60)
    print("本脚本将协助您升级客户关怀模块到最新版本")
    print("主要变更：")
    print("  ✅ 负责业务员 → 负责CRM团队")
    print("  ✅ 生日信息仅个人客户显示")
    print("  ✅ 关怀提醒仅公司客户显示")
    print("  ✅ 移除生日提醒类型")
    print("  ✅ 新增创建提醒快速操作")
    print("=" * 60)

def check_prerequisites():
    """检查升级前提条件"""
    print("\n🔍 检查升级前提条件...")
    
    # 检查是否在Odoo目录
    if not os.path.exists('odoo-bin'):
        print("❌ 错误：请在Odoo根目录下运行此脚本")
        return False
    
    # 检查模块是否存在
    if not os.path.exists('myaddons/simple_customer_care/__manifest__.py'):
        print("❌ 错误：找不到simple_customer_care模块")
        return False
    
    print("✅ 前提条件检查通过")
    return True

def backup_reminder():
    """提醒用户备份"""
    print("\n⚠️  重要提醒：")
    print("1. 请确保已备份数据库")
    print("2. 建议在测试环境先进行升级测试")
    print("3. 升级过程中请勿中断")
    
    response = input("\n是否已完成备份并继续升级？(y/N): ")
    return response.lower() in ['y', 'yes']

def run_upgrade(database, config_file=None):
    """执行模块升级"""
    print(f"\n🔄 开始升级数据库: {database}")
    
    # 构建升级命令
    cmd_parts = [
        'python', 'odoo-bin',
        '-u', 'simple_customer_care',
        '-d', database,
        '--stop-after-init'
    ]
    
    if config_file:
        cmd_parts.extend(['-c', config_file])
    
    cmd = ' '.join(cmd_parts)
    print(f"执行命令: {cmd}")
    
    # 执行升级
    exit_code = os.system(cmd)
    
    if exit_code == 0:
        print("✅ 模块升级完成！")
        return True
    else:
        print("❌ 模块升级失败！")
        return False

def post_upgrade_instructions():
    """升级后说明"""
    print("\n📋 升级后操作指南：")
    print("1. 登录Odoo系统")
    print("2. 进入客户关怀仪表板，检查功能是否正常")
    print("3. 为现有客户设置CRM团队（推荐）")
    print("4. 检查个人/公司客户的字段显示是否正确")
    print("5. 测试新的'创建提醒'快速操作")
    print("\n📖 详细测试指南请参考: UPGRADE_TEST.md")
    print("📄 升级说明文档请参考: UPGRADE_V1.3.0_SUMMARY.md")

def main():
    """主函数"""
    parser = argparse.ArgumentParser(description='Simple Customer Care 升级脚本')
    parser.add_argument('--database', '-d', required=True, help='数据库名称')
    parser.add_argument('--config', '-c', help='Odoo配置文件路径')
    parser.add_argument('--force', '-f', action='store_true', help='强制升级，跳过确认')
    
    args = parser.parse_args()
    
    # 打印横幅
    print_banner()
    
    # 检查前提条件
    if not check_prerequisites():
        sys.exit(1)
    
    # 备份提醒
    if not args.force and not backup_reminder():
        print("升级已取消")
        sys.exit(0)
    
    # 执行升级
    if run_upgrade(args.database, args.config):
        post_upgrade_instructions()
        print("\n🎉 升级成功完成！")
    else:
        print("\n💥 升级失败，请检查错误信息")
        sys.exit(1)

if __name__ == '__main__':
    main()