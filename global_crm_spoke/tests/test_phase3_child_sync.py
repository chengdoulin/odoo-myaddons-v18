# -*- coding: utf-8 -*-

import logging
from odoo.tests.common import TransactionCase

_logger = logging.getLogger(__name__)


class TestPhase3ChildSync(TransactionCase):
    """Test cases for Phase 3: Child Contact Synchronization"""
    
    def setUp(self):
        super().setUp()
        
        # Create test sync configuration
        self.sync_config = self.env['sync.central.config'].create({
            'name': 'Test Hub',
            'url': 'https://test-hub.example.com',
            'db_name': 'test_db',
            'username': 'test_user',
            'api_key': 'test_key_123',
        })
        
        # Create test parent partner
        self.parent_partner = self.env['res.partner'].create({
            'name': 'Test Company',
            'is_company': True,
            'x_source': 'central_hub',
            'x_hub_id': 100,
        })
    
    def test_01_prepare_vals_with_spoke_parent_id(self):
        """Test _prepare_partner_vals with spoke parent_id (integer)"""
        _logger.info("[TEST] Testing prepare vals with spoke parent_id")
        
        child_data = {
            'id': 200,
            'name': 'John Doe',
            'email': 'john@test.com',
            'parent_id': self.parent_partner.id,  # Already spoke ID
            'is_company': False,
        }
        
        vals = self.sync_config._prepare_partner_vals(child_data)
        
        self.assertEqual(vals['parent_id'], self.parent_partner.id)
        self.assertEqual(vals['name'], 'John Doe')
        self.assertEqual(vals['x_hub_id'], 200)
        
        _logger.info("[TEST] Prepare vals with spoke parent_id: PASSED")
    
    def test_02_prepare_vals_with_hub_parent_id(self):
        """Test _prepare_partner_vals with hub parent_id ([id, name] format)"""
        _logger.info("[TEST] Testing prepare vals with hub parent_id")
        
        child_data = {
            'id': 201,
            'name': 'Jane Doe',
            'email': 'jane@test.com',
            'parent_id': [100, 'Test Company'],  # Hub format
            'is_company': False,
        }
        
        vals = self.sync_config._prepare_partner_vals(child_data)
        
        # Should find parent by x_hub_id=100
        self.assertEqual(vals['parent_id'], self.parent_partner.id)
        self.assertEqual(vals['name'], 'Jane Doe')
        
        _logger.info("[TEST] Prepare vals with hub parent_id: PASSED")
    
    def test_03_prepare_vals_with_missing_parent(self):
        """Test _prepare_partner_vals when parent not found"""
        _logger.info("[TEST] Testing prepare vals with missing parent")
        
        child_data = {
            'id': 202,
            'name': 'Bob Smith',
            'email': 'bob@test.com',
            'parent_id': [999, 'Missing Company'],  # Non-existent parent
            'is_company': False,
        }
        
        vals = self.sync_config._prepare_partner_vals(child_data)
        
        # Should set parent_id to False
        self.assertEqual(vals['parent_id'], False)
        self.assertEqual(vals['name'], 'Bob Smith')
        
        _logger.info("[TEST] Prepare vals with missing parent: PASSED")
    
    def test_04_match_or_create_child(self):
        """Test _match_or_create_partner for child contacts"""
        _logger.info("[TEST] Testing match or create child")
        
        child_data = {
            'id': 203,
            'name': 'Alice Johnson',
            'email': 'alice@test.com',
            'parent_id': self.parent_partner.id,
            'is_company': False,
        }
        
        result = self.sync_config._match_or_create_partner(child_data, is_child=True)
        
        self.assertEqual(result, 'created')
        
        # Verify child was created
        child = self.env['res.partner'].search([('x_hub_id', '=', 203)])
        self.assertTrue(child.exists())
        self.assertEqual(child.parent_id.id, self.parent_partner.id)
        self.assertEqual(child.name, 'Alice Johnson')
        
        _logger.info("[TEST] Match or create child: PASSED")
    
    def test_05_match_or_create_with_return_partner(self):
        """Test _match_or_create_partner with return_partner=True"""
        _logger.info("[TEST] Testing match or create with return_partner")
        
        parent_data = {
            'id': 104,
            'name': 'Another Company',
            'is_company': True,
        }
        
        result, partner = self.sync_config._match_or_create_partner(
            parent_data, 
            return_partner=True
        )
        
        self.assertEqual(result, 'created')
        self.assertTrue(partner.exists())
        self.assertEqual(partner.name, 'Another Company')
        self.assertEqual(partner.x_hub_id, 104)
        
        _logger.info("[TEST] Match or create with return_partner: PASSED")
    
    def test_06_update_child_with_is_child_flag(self):
        """Test _update_partner with is_child=True"""
        _logger.info("[TEST] Testing update child with is_child flag")
        
        # Create existing child
        child = self.env['res.partner'].create({
            'name': 'Existing Child',
            'email': 'existing@test.com',
            'x_source': 'central_hub',
            'x_hub_id': 205,
            'parent_id': self.parent_partner.id,
        })
        
        # Update data
        update_data = {
            'id': 205,
            'name': 'Updated Child Name',
            'email': 'updated@test.com',
            'parent_id': self.parent_partner.id,
        }
        
        result = self.sync_config._update_partner(
            child, 
            update_data, 
            'x_hub_id',
            is_child=True
        )
        
        self.assertEqual(result, 'updated')
        self.assertEqual(child.name, 'Updated Child Name')
        self.assertEqual(child.email, 'updated@test.com')
        
        _logger.info("[TEST] Update child with is_child flag: PASSED")
    
    def test_07_child_matching_by_email(self):
        """Test child matching by email"""
        _logger.info("[TEST] Testing child matching by email")
        
        # Create existing child without x_hub_id
        child = self.env['res.partner'].create({
            'name': 'Child Without Hub ID',
            'email': 'unique@test.com',
            'parent_id': self.parent_partner.id,
        })
        
        # Try to sync with same email
        child_data = {
            'id': 206,
            'name': 'Child With Hub ID',
            'email': 'unique@test.com',
            'parent_id': self.parent_partner.id,
        }
        
        result = self.sync_config._match_or_create_partner(child_data, is_child=True)
        
        # Should update existing child and backfill x_hub_id
        self.assertEqual(result, 'updated')
        self.assertEqual(child.x_hub_id, 206)
        self.assertEqual(child.name, 'Child With Hub ID')
        
        _logger.info("[TEST] Child matching by email: PASSED")


class TestPhase3ModuleFieldSelection(TransactionCase):
    """Test cases for Phase 3: Module Field Selection"""
    
    def setUp(self):
        super().setUp()
        
        self.sync_config = self.env['sync.central.config'].create({
            'name': 'Test Hub',
            'url': 'https://test-hub.example.com',
            'db_name': 'test_db',
            'username': 'test_user',
            'api_key': 'test_key_123',
            'use_default_fields': False,
        })
    
    def test_01_get_field_module(self):
        """Test _get_field_module method"""
        _logger.info("[TEST] Testing get field module")
        
        # Test basic field
        module = self.sync_config._get_field_module('name')
        self.assertEqual(module, 'base')
        
        # Test access control field
        module = self.sync_config._get_field_module('x_access_restricted')
        self.assertEqual(module, 'customer_access_control')
        
        # Test stage field
        module = self.sync_config._get_field_module('stage_id')
        self.assertEqual(module, 'partner_stage')
        
        # Test unknown field
        module = self.sync_config._get_field_module('unknown_field')
        self.assertEqual(module, 'other')
        
        _logger.info("[TEST] Get field module: PASSED")
    
    def test_02_get_module_display_name(self):
        """Test _get_module_display_name method"""
        _logger.info("[TEST] Testing get module display name")
        
        display = self.sync_config._get_module_display_name('base')
        self.assertEqual(display, 'Basic Odoo Fields')
        
        display = self.sync_config._get_module_display_name('customer_access_control')
        self.assertEqual(display, 'Customer Access Control')
        
        display = self.sync_config._get_module_display_name('unknown')
        self.assertEqual(display, 'unknown')
        
        _logger.info("[TEST] Get module display name: PASSED")
    
    def test_03_action_select_basic_fields(self):
        """Test action_select_basic_fields"""
        _logger.info("[TEST] Testing action select basic fields")
        
        result = self.sync_config.action_select_basic_fields()
        
        # Should have selected some fields
        self.assertTrue(len(self.sync_config.sync_field_ids) > 0)
        
        # Check that basic fields are included
        field_names = self.sync_config.sync_field_ids.mapped('name')
        self.assertIn('name', field_names)
        self.assertIn('email', field_names)
        self.assertIn('phone', field_names)
        
        _logger.info("[TEST] Action select basic fields: PASSED")
    
    def test_04_action_select_access_control_fields(self):
        """Test action_select_access_control_fields"""
        _logger.info("[TEST] Testing action select access control fields")
        
        # First select basic fields
        self.sync_config.action_select_basic_fields()
        initial_count = len(self.sync_config.sync_field_ids)
        
        # Then add access control fields
        self.sync_config.action_select_access_control_fields()
        
        # Should have more fields now
        self.assertGreaterEqual(len(self.sync_config.sync_field_ids), initial_count)
        
        _logger.info("[TEST] Action select access control fields: PASSED")
    
    def test_05_action_select_all_fields(self):
        """Test action_select_all_fields"""
        _logger.info("[TEST] Testing action select all fields")
        
        result = self.sync_config.action_select_all_fields()
        
        # Should have selected many fields
        self.assertTrue(len(self.sync_config.sync_field_ids) > 10)
        
        # Check that fields from different modules are included
        field_names = self.sync_config.sync_field_ids.mapped('name')
        self.assertIn('name', field_names)  # base
        
        _logger.info("[TEST] Action select all fields: PASSED")
