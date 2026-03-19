#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Simple Customer Care 数据库修复脚本
手动清理 salesperson_id 字段引用问题

使用方法：
python fix_database.py --database your_db_name --config /path/to/odoo.conf
"""

import argparse
import sys
import os
import psycopg2
from configparser import ConfigParser

def read_odoo_config(config_file):
    """读取Odoo配置文件"""
    config = ConfigParser()
    config.read(config_file)
    
    db_config = {}
    if 'options' in config:
        db_config['host'] = config.get('options', 'db_host', fallback='localhost')
        db_config['port'] = config.get('options', 'db_port', fallback='5432')
        db_config['user'] = config.get('options', 'db_user', fallback='odoo')
        db_config['password'] = config.get('options', 'db_password', fallback='')
    
    return db_config

def connect_database(database, config_file=None):
    """连接数据库"""
    if config_file and os.path.exists(config_file):
        db_config = read_odoo_config(config_file)
        conn = psycopg2.connect(
            host=db_config.get('host', 'localhost'),
            port=db_config.get('port', '5432'),
            database=database,
            user=db_config.get('user', 'odoo'),
            password=db_config.get('password', '')
        )
    else:
        # 使用默认配置
        conn = psycopg2.connect(
            host='localhost',
            port='5432',
            database=database,
            user='odoo',
            password='odoo'
        )
    
    return conn

def fix_salesperson_field(conn):
    """修复 salesperson_id 字段问题"""
    cursor = conn.cursor()
    
    print("🔍 检查数据库中的 salesperson_id 字段...")
    
    # 检查字段是否存在
    cursor.execute("""
        SELECT column_name 
        FROM information_schema.columns 
        WHERE table_name = 'res_partner' 
        AND column_name = 'salesperson_id'
    """)
    
    field_exists = cursor.fetchone()
    
    if field_exists:
        print("✅ 发现 salesperson_id 字段，开始迁移数据...")
        
        # 迁移数据到 user_id
        cursor.execute("""
            UPDATE res_partner 
            SET user_id = salesperson_id 
            WHERE user_id IS NULL 
            AND salesperson_id IS NOT NULL
        """)
        
        migrated_count = cursor.rowcount
        print(f"✅ 迁移了 {migrated_count} 条记录")
        
        # 删除字段
        cursor.execute("ALTER TABLE res_partner DROP COLUMN salesperson_id")
        print("✅ 删除了 salesperson_id 字段")
    else:
        print("ℹ️  未发现 salesperson_id 字段")
    
    # 清理字段定义记录
    cursor.execute("""
        DELETE FROM ir_model_fields 
        WHERE model = 'res.partner' 
        AND name = 'salesperson_id'
        AND module = 'simple_customer_care'
    """)
    
    deleted_fields = cursor.rowcount
    if deleted_fields > 0:
        print(f"✅ 清理了 {deleted_fields} 个字段定义记录")
    
    # 清理翻译记录
    cursor.execute("""
        DELETE FROM ir_translation 
        WHERE name LIKE '%salesperson_id%' 
        AND module = 'simple_customer_care'
    """)
    
    deleted_translations = cursor.rowcount
    if deleted_translations > 0:
        print(f"✅ 清理了 {deleted_translations} 个翻译记录")
    
    # 提交更改
    conn.commit()
    cursor.close()

def main():
    """主函数"""
    parser = argparse.ArgumentParser(description='Simple Customer Care 数据库修复脚本')
    parser.add_argument('--database', '-d', required=True, help='数据库名称')
    parser.add_argument('--config', '-c', help='Odoo配置文件路径')
    parser.add_argument('--force', '-f', action='store_true', help='强制执行，跳过确认')
    
    args = parser.parse_args()
    
    print("=" * 60)
    print("🔧 Simple Customer Care 数据库修复脚本")
    print("=" * 60)
    print(f"数据库: {args.database}")
    print("修复内容:")
    print("  - 迁移 salesperson_id 数据到 user_id")
    print("  - 删除 salesperson_id 字段")
    print("  - 清理相关的字段定义和翻译记录")
    print("=" * 60)
    
    if not args.force:
        response = input("\n⚠️  这将修改数据库结构，请确保已备份数据库。继续？(y/N): ")
        if response.lower() not in ['y', 'yes']:
            print("操作已取消")
            sys.exit(0)
    
    try:
        # 连接数据库
        print(f"\n🔌 连接数据库 {args.database}...")
        conn = connect_database(args.database, args.config)
        
        # 执行修复
        fix_salesperson_field(conn)
        
        # 关闭连接
        conn.close()
        
        print("\n🎉 数据库修复完成！")
        print("\n📋 下一步操作：")
        print("1. 重启Odoo服务")
        print("2. 升级模块: python odoo-bin -u simple_customer_care -d your_database --stop-after-init")
        
    except psycopg2.Error as e:
        print(f"\n❌ 数据库错误: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ 执行错误: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()