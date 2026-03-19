# -*- coding: utf-8 -*-


def post_init_hook(env):
    """安装后钩子：创建定时任务"""
    
    # 检查定时任务是否已存在
    cron = env['ir.cron'].search([
        ('name', '=', 'CRM: Check Overdue Leads'),
    ], limit=1)
    
    if not cron:
        # 创建定时任务
        try:
            env['ir.cron'].create({
                'name': 'CRM: Check Overdue Leads',
                'model_id': env.ref('crm.model_crm_lead').id,
                'state': 'code',
                'code': 'model._cron_check_overdue_leads()',
                'user_id': env.ref('base.user_root').id,
                'interval_number': 1,
                'interval_type': 'days',
                'numbercall': -1,
                'active': True,
                'doall': False,
            })
            print("✅ 定时任务 'CRM: Check Overdue Leads' 创建成功")
        except Exception as e:
            print(f"⚠️ 创建定时任务失败: {e}")
            print("ℹ️ 你可以稍后手动创建定时任务")
    else:
        print("ℹ️ 定时任务 'CRM: Check Overdue Leads' 已存在")
