# -*- coding: utf-8 -*-
"""
Simple Customer Care 升级后迁移脚本
确保数据一致性
"""

import logging

_logger = logging.getLogger(__name__)

def migrate(cr, version):
    """升级后迁移脚本"""
    _logger.info("开始执行 Simple Customer Care 升级后迁移...")
    
    # 确保所有客户都有正确的用户分配
    # 如果客户有 team_id 但没有 user_id，则从团队获取负责人
    cr.execute("""
        UPDATE res_partner 
        SET user_id = (
            SELECT user_id 
            FROM crm_team 
            WHERE crm_team.id = res_partner.team_id 
            AND crm_team.user_id IS NOT NULL
        )
        WHERE team_id IS NOT NULL 
        AND user_id IS NULL
        AND EXISTS (
            SELECT 1 FROM crm_team 
            WHERE crm_team.id = res_partner.team_id 
            AND crm_team.user_id IS NOT NULL
        )
    """)
    
    updated_partners = cr.rowcount
    if updated_partners > 0:
        _logger.info(f"为 {updated_partners} 个客户设置了团队负责人")
    
    # 清理可能残留的翻译记录
    cr.execute("""
        DELETE FROM ir_translation 
        WHERE name LIKE '%salesperson_id%' 
        AND module = 'simple_customer_care'
    """)
    
    deleted_translations = cr.rowcount
    if deleted_translations > 0:
        _logger.info(f"清理了 {deleted_translations} 个翻译记录")
    
    # 更新提醒记录的用户分配
    # 如果提醒的客户有新的 user_id，更新提醒的负责人
    cr.execute("""
        UPDATE simple_customer_care_reminder 
        SET user_id = res_partner.user_id
        FROM res_partner 
        WHERE simple_customer_care_reminder.partner_id = res_partner.id
        AND res_partner.user_id IS NOT NULL
        AND simple_customer_care_reminder.user_id != res_partner.user_id
    """)
    
    updated_reminders = cr.rowcount
    if updated_reminders > 0:
        _logger.info(f"更新了 {updated_reminders} 个提醒记录的负责人")
    
    _logger.info("Simple Customer Care 升级后迁移完成")