#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据迁移脚本 - Simple Customer Care v1.3.5
将访问方式从旧值迁移到新值

使用方法：
1. 在 Odoo 后台 -> 技术 -> Python 代码中执行
2. 或者通过 odoo shell 执行

作者: sander lin
日期: 2026-02-10
"""

def migrate_visit_type():
    """
    迁移访问记录的访问方式字段
    
    旧值 → 新值映射:
    - 'phone' (电话访问) → 'call_meeting' (Follow-up Call / Online Meeting)
    - 'meeting' (会议) → 'call_meeting' (Follow-up Call / Online Meeting)
    - 'visit' (上门拜访) → 'visit' (In-Person Visit) - 保持不变
    - 'email' (邮件沟通) → 'email' (Email Communication) - 保持不变
    - 'other' (其他) → 'other' (Other) - 保持不变
    """
    
    # 查找所有需要迁移的记录（phone 和 meeting）
    visit_records = env['simple.customer.visit.record'].search([
        ('visit_type', 'in', ['phone', 'meeting'])
    ])
    
    if not visit_records:
        print("没有需要迁移的访问记录")
        return
    
    print(f"找到 {len(visit_records)} 条需要迁移的访问记录")
    
    # 统计信息
    phone_count = 0
    meeting_count = 0
    
    # 迁移数据
    for record in visit_records:
        old_type = record.visit_type
        
        if old_type == 'phone':
            phone_count += 1
        elif old_type == 'meeting':
            meeting_count += 1
        
        # 更新为新值
        record.write({'visit_type': 'call_meeting'})
    
    # 输出统计信息
    print("\n迁移完成！")
    print(f"- 从 'phone' (电话访问) 迁移: {phone_count} 条")
    print(f"- 从 'meeting' (会议) 迁移: {meeting_count} 条")
    print(f"- 总计迁移: {len(visit_records)} 条")
    print(f"\n所有记录已更新为 'call_meeting' (Follow-up Call / Online Meeting)")
    
    return {
        'total': len(visit_records),
        'phone': phone_count,
        'meeting': meeting_count
    }


def verify_migration():
    """
    验证迁移结果
    检查是否还有旧的访问方式值
    """
    print("\n开始验证迁移结果...")
    
    # 检查是否还有旧值
    old_records = env['simple.customer.visit.record'].search([
        ('visit_type', 'in', ['phone', 'meeting'])
    ])
    
    if old_records:
        print(f"⚠️ 警告：还有 {len(old_records)} 条记录使用旧的访问方式值")
        for record in old_records:
            print(f"  - ID: {record.id}, 客户: {record.partner_id.name}, 访问方式: {record.visit_type}")
        return False
    else:
        print("✓ 验证通过：没有发现旧的访问方式值")
    
    # 统计新值的分布
    call_meeting_count = env['simple.customer.visit.record'].search_count([
        ('visit_type', '=', 'call_meeting')
    ])
    visit_count = env['simple.customer.visit.record'].search_count([
        ('visit_type', '=', 'visit')
    ])
    email_count = env['simple.customer.visit.record'].search_count([
        ('visit_type', '=', 'email')
    ])
    other_count = env['simple.customer.visit.record'].search_count([
        ('visit_type', '=', 'other')
    ])
    
    print("\n当前访问方式分布：")
    print(f"- Follow-up Call / Online Meeting: {call_meeting_count} 条")
    print(f"- In-Person Visit: {visit_count} 条")
    print(f"- Email Communication: {email_count} 条")
    print(f"- Other: {other_count} 条")
    
    return True


def rollback_migration():
    """
    回滚迁移（仅用于测试）
    注意：这个函数无法准确区分原来是 phone 还是 meeting
    """
    print("⚠️ 警告：回滚操作无法准确恢复原始数据")
    print("因为 'phone' 和 'meeting' 都被合并为 'call_meeting'")
    
    response = input("是否继续回滚？将所有 'call_meeting' 改回 'phone' (y/n): ")
    
    if response.lower() != 'y':
        print("已取消回滚操作")
        return
    
    # 将所有 call_meeting 改回 phone
    records = env['simple.customer.visit.record'].search([
        ('visit_type', '=', 'call_meeting')
    ])
    
    for record in records:
        record.write({'visit_type': 'phone'})
    
    print(f"已将 {len(records)} 条记录从 'call_meeting' 回滚为 'phone'")


# ============================================
# 主执行函数
# ============================================

def main():
    """
    主执行函数
    """
    print("=" * 60)
    print("Simple Customer Care v1.3.5 - 访问方式数据迁移")
    print("=" * 60)
    
    # 执行迁移
    result = migrate_visit_type()
    
    # 验证迁移
    verify_migration()
    
    print("\n" + "=" * 60)
    print("迁移完成！")
    print("=" * 60)


# 在 Odoo 后台执行时，直接调用 main()
if __name__ == '__main__':
    main()
else:
    # 在 Odoo shell 或后台 Python 代码中执行
    main()
