# -*- coding: utf-8 -*-
{
    'name': 'CRM Pipeline Extension',
    'version': '18.0.1.4.0',
    'category': 'Sales/CRM',
    'summary': 'CRM Pipeline阶段扩展 - Lost和DueDate管理',
    'description': """
CRM Pipeline Extension
======================
扩展CRM Pipeline的功能：

功能特性：
---------
1. 新增Lost阶段管理
   - 点击Lost按钮时强制填写丢单原因
   - 自动归类到Lost阶段

2. 新增DueDate阶段管理
   - 当当前日期超过Expected Closing日期时自动归类
   - 基于标准的Expected Closing字段进行跟踪

3. Expected Closing日期增强
   - 设置为必填字段
   - 启用变更跟踪（tracking）
   - 记录日期变更历史（上次日期和变更日期）

4. 机率字段 (v1.4.0新增)
   - 新增必填的机率选择字段
   - 可选值：< 25%, < 50%, < 75%, < 100%
   - 显示在Expected Closing字段后面
   - 在Pipeline卡片视图中显示

5. Pipeline卡片视图增强
   - 显示创建日期
   - 显示Expected Closing日期
   - 显示机率等级
   - 显示最后修订日期
    """,
    'author': 'sander lin',
    'website': 'https://www.kian.com.cn',
    'license': 'LGPL-3',
    'depends': ['crm'],
    'data': [
        'security/ir.model.access.csv',
        'data/crm_stage_data.xml',
        'data/crm_lost_reason_data.xml',
        'data/ir_cron_data.xml',  # 定时任务
        'wizard/crm_lead_lost_views.xml',
        'views/crm_lead_views.xml',
    ],
    'post_init_hook': 'post_init_hook',
    'installable': True,
    'application': False,
    'auto_install': False,
}
