#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
快速修复脚本：为 res_partner 表添加 social_media_link 字段

使用方法：
1. 确保 Odoo 服务已停止
2. 在命令行中运行此脚本：
   python fix_social_media_link_field.py

或者直接在 PostgreSQL 中执行 SQL 语句
"""

import psycopg2
import sys

def fix_field():
    """在数据库中添加 social_media_link 字段"""
    
    # 数据库连接配置 - 请根据实际情况修改
    DB_CONFIG = {
        'host': 'localhost',
        'port': 5432,
        'database': 'your_database_name',  # 修改为你的数据库名
        'user': 'odoo',                     # 修改为你的数据库用户
        'password': 'odoo'                  # 修改为你的数据库密码
    }
    
    print("=" * 60)
    print("Partner Custom Fields - 字段修复脚本")
    print("=" * 60)
    print("\n注意：运行此脚本前请确保 Odoo 服务已停止！\n")
    
    # 确认是否继续
    response = input("是否继续？(yes/no): ").strip().lower()
    if response != 'yes':
        print("操作已取消")
        return
    
    try:
        # 连接数据库
        print("\n正在连接数据库...")
        conn = psycopg2.connect(**DB_CONFIG)
        cursor = conn.cursor()
        print("✓ 数据库连接成功")
        
        # 检查字段是否已存在
        print("\n检查 social_media_link 字段是否存在...")
        cursor.execute("""
            SELECT column_name 
            FROM information_schema.columns 
            WHERE table_name='res_partner' 
            AND column_name='social_media_link'
        """)
        
        if cursor.fetchone():
            print("✓ 字段已存在，无需创建")
        else:
            print("✗ 字段不存在，正在创建...")
            
            # 添加字段
            cursor.execute("""
                ALTER TABLE res_partner 
                ADD COLUMN social_media_link TEXT
            """)
            
            conn.commit()
            print("✓ 字段创建成功")
        
        # 验证字段
        print("\n验证字段...")
        cursor.execute("""
            SELECT column_name, data_type 
            FROM information_schema.columns 
            WHERE table_name='res_partner' 
            AND column_name='social_media_link'
        """)
        
        result = cursor.fetchone()
        if result:
            print(f"✓ 字段验证成功: {result[0]} ({result[1]})")
        else:
            print("✗ 字段验证失败")
            return
        
        # 关闭连接
        cursor.close()
        conn.close()
        
        print("\n" + "=" * 60)
        print("修复完成！")
        print("=" * 60)
        print("\n下一步操作：")
        print("1. 启动 Odoo 服务")
        print("2. 使用 -u partner_custom_fields 参数升级模块：")
        print("   python odoo-bin -c odoo.conf -u partner_custom_fields")
        print("3. 或者在 Web 界面中升级模块")
        print("\n")
        
    except psycopg2.Error as e:
        print(f"\n✗ 数据库错误: {e}")
        print("\n请检查：")
        print("1. 数据库连接配置是否正确")
        print("2. 数据库用户是否有足够的权限")
        print("3. Odoo 服务是否已停止")
        sys.exit(1)
    except Exception as e:
        print(f"\n✗ 发生错误: {e}")
        sys.exit(1)


def print_manual_sql():
    """打印手动 SQL 语句"""
    print("\n" + "=" * 60)
    print("手动 SQL 语句")
    print("=" * 60)
    print("\n如果你想手动在 PostgreSQL 中执行，请使用以下 SQL：\n")
    print("-- 添加 social_media_link 字段")
    print("ALTER TABLE res_partner ADD COLUMN IF NOT EXISTS social_media_link TEXT;")
    print("\n-- 验证字段")
    print("SELECT column_name, data_type FROM information_schema.columns")
    print("WHERE table_name='res_partner' AND column_name='social_media_link';")
    print("\n")


if __name__ == '__main__':
    print("\n请选择操作：")
    print("1. 自动修复（需要配置数据库连接）")
    print("2. 显示手动 SQL 语句")
    print("3. 退出")
    
    choice = input("\n请输入选项 (1/2/3): ").strip()
    
    if choice == '1':
        print("\n请先编辑脚本，修改 DB_CONFIG 中的数据库连接信息！")
        print("然后重新运行脚本。\n")
        # fix_field()  # 取消注释以启用自动修复
    elif choice == '2':
        print_manual_sql()
    else:
        print("退出")
