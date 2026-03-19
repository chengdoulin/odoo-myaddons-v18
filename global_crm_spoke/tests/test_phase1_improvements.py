# -*- coding: utf-8 -*-

"""
Phase 1 Improvements Unit Tests

Tests for:
- Task 1: Per-record timestamp field
- Task 2: Enhanced duplicate detection
- Task 3: Update mechanism fix
"""

from odoo.tests import TransactionCase
from odoo.exceptions import ValidationError
from datetime import datetime, timedelta


class TestPhase1Improvements(TransactionCase):
    
    def setUp(self):
        super().setUp()
        
        # Create test sync configuration
        self.config = self.env['sync.central.config'].create({
            'name': 'Test Config',
            'url': 'http://test.example.com',
            'db_name': 'test_db',
            'username': 'test_user',
            'api_key': 'test_key',
        })
    
    # ========== Task 1: Per-record timestamp tests ==========
    
    def test_01_x_last_sync_date_field_exists(self):
        """Test that x_last_sync_date field exists on res.partner"""
        partner = self.env['res.partner'].create({
            'name': 'Test Partner',
        })
        
        # Field should exist
        self.assertTrue(hasattr(partner, 'x_last_sync_date'))
        
        # Should be None initially
        self.assertFalse(partner.x_last_sync_date)
    
    def test_02_x_last_sync_date_set_on_sync(self):
        """Test that x_last_sync_date is set when partner is synced"""
        partner_data = {
            'id': 100,
            'name': 'Synced Partner',
            'vat': 'TEST100',
            'phone': '123-456-7890',
            'email': 'test@example.com',
        }
        
        # Prepare vals
        vals = self.config._prepare_partner_vals(partner_data)
        
        # x_last_sync_date should be set
        self.assertIn('x_last_sync_date', vals)
        self.assertIsNotNone(vals['x_last_sync_date'])
    
    def test_03_x_last_sync_date_updated_on_update(self):
        """Test that x_last_sync_date is updated when partner is re-synced"""
        # Create partner with old sync date
        old_date = datetime.now() - timedelta(days=1)
        partner = self.env['res.partner'].create({
            'name': 'Test Partner',
            'x_hub_id': 200,
            'x_source': 'central_hub',
            'x_last_sync_date': old_date,
        })
        
        # Simulate update
        partner_data = {
            'id': 200,
            'name': 'Updated Partner',
            'phone': '999-888-7777',
        }
        
        result = self.config._match_or_create_partner(partner_data)
        
        # Should be updated
        self.assertEqual(result, 'updated')
        
        # Refresh partner
        partner.refresh()
        
        # x_last_sync_date should be newer
        self.assertGreater(partner.x_last_sync_date, old_date)
    
    # ========== Task 2: Enhanced matching tests ==========
    
    def test_04_matching_priority_x_hub_id(self):
        """Test that x_hub_id has highest matching priority"""
        # Create partner with x_hub_id
        partner1 = self.env['res.partner'].create({
            'name': 'Partner 1',
            'vat': 'VAT123',
            'x_hub_id': 100,
        })
        
        # Create another with same VAT but different hub_id
        partner2 = self.env['res.partner'].create({
            'name': 'Partner 2',
            'vat': 'VAT123',
            'x_hub_id': 200,
        })
        
        # Hub data matches partner1's hub_id
        partner_data = {
            'id': 100,
            'name': 'Updated Name',
            'vat': 'VAT123',
        }
        
        result = self.config._match_or_create_partner(partner_data)
        
        # Should update partner1, not partner2
        self.assertEqual(result, 'updated')
        partner1.refresh()
        partner2.refresh()
        self.assertEqual(partner1.name, 'Updated Name')
        self.assertEqual(partner2.name, 'Partner 2')  # Unchanged
    
    def test_05_matching_fallback_to_vat(self):
        """Test VAT matching when x_hub_id not found"""
        # Create partner without hub_id
        partner = self.env['res.partner'].create({
            'name': 'Test Partner',
            'vat': 'VAT456',
        })
        
        # Hub data with different hub_id
        partner_data = {
            'id': 300,
            'name': 'Updated via VAT',
            'vat': 'VAT456',
        }
        
        result = self.config._match_or_create_partner(partner_data)
        
        # Should update and backfill x_hub_id
        self.assertEqual(result, 'updated')
        partner.refresh()
        self.assertEqual(partner.name, 'Updated via VAT')
        self.assertEqual(partner.x_hub_id, 300)
    
    def test_06_matching_fallback_to_email(self):
        """Test email matching when VAT not available"""
        # Create partner with email but no VAT
        partner = self.env['res.partner'].create({
            'name': 'Test Partner',
            'email': 'test@example.com',
        })
        
        # Hub data without VAT
        partner_data = {
            'id': 400,
            'name': 'Updated via Email',
            'email': 'test@example.com',
            'vat': False,
        }
        
        result = self.config._match_or_create_partner(partner_data)
        
        # Should update and backfill x_hub_id
        self.assertEqual(result, 'updated')
        partner.refresh()
        self.assertEqual(partner.name, 'Updated via Email')
        self.assertEqual(partner.x_hub_id, 400)
    
    def test_07_matching_fallback_to_ref(self):
        """Test ref matching"""
        # Create partner with ref
        partner = self.env['res.partner'].create({
            'name': 'Test Partner',
            'ref': 'REF123',
        })
        
        # Hub data
        partner_data = {
            'id': 500,
            'name': 'Updated via Ref',
            'ref': 'REF123',
            'vat': False,
            'email': False,
        }
        
        result = self.config._match_or_create_partner(partner_data)
        
        # Should update
        self.assertEqual(result, 'updated')
        partner.refresh()
        self.assertEqual(partner.name, 'Updated via Ref')
        self.assertEqual(partner.x_hub_id, 500)
    
    def test_08_matching_fallback_to_name_phone(self):
        """Test name+phone matching as last resort"""
        # Create partner with name and phone
        partner = self.env['res.partner'].create({
            'name': 'Test Partner',
            'phone': '555-1234',
        })
        
        # Hub data
        partner_data = {
            'id': 600,
            'name': 'Test Partner',
            'phone': '555-1234',
            'vat': False,
            'email': False,
            'ref': False,
        }
        
        result = self.config._match_or_create_partner(partner_data)
        
        # Should update
        self.assertEqual(result, 'updated')
        partner.refresh()
        self.assertEqual(partner.x_hub_id, 600)
    
    def test_09_create_when_no_match(self):
        """Test that new partner is created when no match found"""
        partner_data = {
            'id': 700,
            'name': 'New Partner',
            'vat': 'NEWVAT',
            'phone': '777-8888',
        }
        
        # Count before
        count_before = self.env['res.partner'].search_count([])
        
        result = self.config._match_or_create_partner(partner_data)
        
        # Should create
        self.assertEqual(result, 'created')
        
        # Count after
        count_after = self.env['res.partner'].search_count([])
        self.assertEqual(count_after, count_before + 1)
        
        # Find created partner
        new_partner = self.env['res.partner'].search([('x_hub_id', '=', 700)])
        self.assertTrue(new_partner)
        self.assertEqual(new_partner.name, 'New Partner')
        self.assertEqual(new_partner.x_source, 'central_hub')
    
    # ========== Task 3: Update mechanism fix tests ==========
    
    def test_10_critical_fields_always_included(self):
        """Test that critical fields are always in sync_fields"""
        # Test with default fields
        self.config.use_default_fields = True
        fields = self.config._get_sync_fields()
        
        self.assertIn('id', fields)
        self.assertIn('name', fields)
        self.assertIn('write_date', fields)
        
        # Test with custom fields
        self.config.use_default_fields = False
        # Select only a few fields
        field_records = self.env['ir.model.fields'].search([
            ('model', '=', 'res.partner'),
            ('name', 'in', ['phone', 'email'])
        ])
        self.config.sync_field_ids = field_records
        
        fields = self.config._get_sync_fields()
        
        # Critical fields should still be included
        self.assertIn('id', fields)
        self.assertIn('name', fields)
        self.assertIn('write_date', fields)
        # Plus selected fields
        self.assertIn('phone', fields)
        self.assertIn('email', fields)
    
    def test_11_update_with_custom_field_selection(self):
        """Test that updates work with custom field selection"""
        # Create partner
        partner = self.env['res.partner'].create({
            'name': 'Test Partner',
            'vat': 'TEST123',
            'x_hub_id': 888,
        })
        
        # Configure custom fields
        self.config.use_default_fields = False
        field_records = self.env['ir.model.fields'].search([
            ('model', '=', 'res.partner'),
            ('name', 'in', ['name', 'phone', 'email'])
        ])
        self.config.sync_field_ids = field_records
        
        # Hub data
        partner_data = {
            'id': 888,
            'name': 'Updated Partner',
            'phone': '555-1234',
        }
        
        result = self.config._match_or_create_partner(partner_data)
        
        # Should update, not create
        self.assertEqual(result, 'updated')
        partner.refresh()
        self.assertEqual(partner.name, 'Updated Partner')
        self.assertEqual(partner.phone, '555-1234')
        
        # Should not create duplicate
        duplicates = self.env['res.partner'].search([('x_hub_id', '=', 888)])
        self.assertEqual(len(duplicates), 1)
    
    def test_12_x_hub_id_backfill(self):
        """Test that x_hub_id is backfilled when missing"""
        # Create partner without x_hub_id
        partner = self.env['res.partner'].create({
            'name': 'Test Partner',
            'vat': 'BACKFILL123',
        })
        
        self.assertFalse(partner.x_hub_id)
        
        # Sync with hub data
        partner_data = {
            'id': 999,
            'name': 'Test Partner',
            'vat': 'BACKFILL123',
        }
        
        result = self.config._match_or_create_partner(partner_data)
        
        # Should update
        self.assertEqual(result, 'updated')
        
        # x_hub_id should be backfilled
        partner.refresh()
        self.assertEqual(partner.x_hub_id, 999)
