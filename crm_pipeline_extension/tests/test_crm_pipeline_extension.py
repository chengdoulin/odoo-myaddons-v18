# -*- coding: utf-8 -*-
from odoo.tests.common import TransactionCase
from odoo.exceptions import UserError
from datetime import date, timedelta
from odoo import fields


class TestCrmPipelineExtension(TransactionCase):

    def setUp(self):
        super(TestCrmPipelineExtension, self).setUp()
        
        # 创建测试用户
        self.user = self.env['res.users'].create({
            'name': 'Test User',
            'login': 'testuser',
            'email': 'test@example.com',
        })
        
        # 获取Lost和DueDate阶段
        self.lost_stage = self.env.ref('crm_pipeline_extension.crm_stage_lost', raise_if_not_found=False)
        self.overdue_stage = self.env.ref('crm_pipeline_extension.crm_stage_overdue', raise_if_not_found=False)
        
        # 创建测试商机
        self.lead = self.env['crm.lead'].create({
            'name': 'Test Lead',
            'partner_id': self.env['res.partner'].create({'name': 'Test Partner'}).id,
            'user_id': self.user.id,
            'due_date': fields.Date.today() + timedelta(days=7),
        })

    def test_due_date_required(self):
        """测试Due Date是否为必填字段"""
        # Due Date应该在创建时自动设置
        self.assertTrue(self.lead.due_date, "Due Date should be set")

    def test_due_date_tracking(self):
        """测试Due Date变更跟踪"""
        original_date = self.lead.due_date
        new_date = fields.Date.today() + timedelta(days=14)
        
        # 修改Due Date
        self.lead.write({'due_date': new_date})
        
        # 验证历史记录
        self.assertEqual(self.lead.previous_due_date, original_date, 
                        "Previous due date should be recorded")
        self.assertTrue(self.lead.due_date_revision_date, 
                       "Revision date should be recorded")

    def test_overdue_detection(self):
        """测试过期检测"""
        # 设置过期日期
        self.lead.write({'due_date': fields.Date.today() - timedelta(days=5)})
        
        # 验证过期状态
        self.assertTrue(self.lead.is_overdue, "Lead should be marked as overdue")
        self.assertEqual(self.lead.overdue_days, 5, "Overdue days should be 5")

    def test_overdue_stage_movement(self):
        """测试自动移动到DueDate阶段"""
        if not self.overdue_stage:
            self.skipTest("DueDate stage not found")
        
        # 设置过期日期
        self.lead.write({'due_date': fields.Date.today() - timedelta(days=1)})
        
        # 触发检查
        self.lead._check_and_move_to_overdue_stage()
        
        # 验证阶段移动
        self.assertEqual(self.lead.stage_id, self.overdue_stage,
                        "Lead should be moved to overdue stage")

    def test_lost_reason_required(self):
        """测试Lost原因必填"""
        # 尝试不填写原因就标记Lost
        result = self.lead.action_set_lost()
        
        # 应该返回向导
        self.assertIsInstance(result, dict, "Should return wizard action")
        self.assertEqual(result.get('res_model'), 'crm.lead.lost',
                        "Should open lost reason wizard")

    def test_not_overdue(self):
        """测试未过期的商机"""
        # 设置未来日期
        self.lead.write({'due_date': fields.Date.today() + timedelta(days=10)})
        
        # 验证未过期
        self.assertFalse(self.lead.is_overdue, "Lead should not be overdue")
        self.assertEqual(self.lead.overdue_days, 0, "Overdue days should be 0")

    def test_create_with_date_deadline(self):
        """测试使用date_deadline创建商机"""
        deadline = fields.Date.today() + timedelta(days=15)
        lead = self.env['crm.lead'].create({
            'name': 'Test Lead 2',
            'date_deadline': deadline,
        })
        
        # Due Date应该使用date_deadline的值
        self.assertEqual(lead.due_date, deadline,
                        "Due date should be set from date_deadline")

    def test_create_without_dates(self):
        """测试不提供日期时的默认值"""
        lead = self.env['crm.lead'].create({
            'name': 'Test Lead 3',
        })
        
        # 应该有默认的Due Date（30天后）
        expected_date = fields.Date.today() + timedelta(days=30)
        self.assertEqual(lead.due_date, expected_date,
                        "Should have default due date")

    def test_won_lead_not_moved_to_overdue(self):
        """测试已Won的商机不会移动到过期阶段"""
        # 设置为Won
        self.lead.action_set_won()
        
        # 设置过期日期
        self.lead.write({'due_date': fields.Date.today() - timedelta(days=1)})
        
        # 触发检查
        self.lead._check_and_move_to_overdue_stage()
        
        # 验证不会移动到过期阶段
        if self.overdue_stage:
            self.assertNotEqual(self.lead.stage_id, self.overdue_stage,
                              "Won lead should not be moved to overdue stage")
