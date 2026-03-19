# -*- coding: utf-8 -*-
"""
Simple Customer Care 升级前迁移脚本
处理 salesperson_id 字段冲突问题
"""

import logging

_logger = logging.getLogger(__name__)

def migrate(cr, version):
    """升级前迁移脚本"""
    _logger.info("开始执行 Simple Customer Care 升级前迁移...")
    
    # 检查是否存在 salesperson_id 字段
    cr.execute("""
        SELECT column_name 
        FROM information_schema.columns 
        WHERE table_name = 'res_partner' 
        AND column_name = 'salesperson_id'
    """)
    
    if cr.fetchone():
        _logger.info("发现 res_partner.salesperson_id 字段，准备迁移数据...")
        
        # 如果存在 salesperson_id 字段，将数据迁移到 user_id
        # 但只有在 user_id 为空时才迁移
        cr.execute("""
            UPDATE res_partner 
            SET user_id = salesperson_id 
            WHERE user_id IS NULL 
            AND salesperson_id IS NOT NULL
        """)
        
        affected_rows = cr.rowcount
        _logger.info(f"迁移了 {affected_rows} 条记录的业务员数据")
        
        # 删除 salesperson_id 字段（如果存在）
        try:
            cr.execute("ALTER TABLE res_partner DROP COLUMN IF EXISTS salesperson_id")
            _logger.info("成功删除 res_partner.salesperson_id 字段")
        except Exception as e:
            _logger.warning(f"删除 salesperson_id 字段时出错: {e}")
    else:
        _logger.info("未发现 salesperson_id 字段，无需迁移")
    
    # 清理可能存在的字段定义记录
    cr.execute("""
        DELETE FROM ir_model_fields 
        WHERE model = 'res.partner' 
        AND name = 'salesperson_id'
        AND module = 'simple_customer_care'
    """)
    
    deleted_fields = cr.rowcount
    if deleted_fields > 0:
        _logger.info(f"清理了 {deleted_fields} 个字段定义记录")
    
    _logger.info("Simple Customer Care 升级前迁移完成")