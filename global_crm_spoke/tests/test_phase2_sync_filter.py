# -*- coding: utf-8 -*-

import logging
from odoo.tests.common import TransactionCase
from odoo.exceptions import ValidationError

_logger = logging.getLogger(__name__)


class TestPhase2SyncFilter(TransactionCase):
    """Test cases for Phase 2: Sync Filter functionality"""
    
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
    
    def test_01_parse_valid_domain(self):
        """Test parsing valid domain syntax"""
        _logger.info("[TEST] Testing valid domain parsing")
        
        # Test simple domain
        self.sync_config.sync_filter_domain = "[('customer_rank', '>', 0)]"
        domain = self.sync_config._parse_sync_filter()
        self.assertEqual(len(domain), 1)
        self.assertEqual(domain[0], ('customer_rank', '>', 0))
        
        # Test complex domain with AND
        self.sync_config.sync_filter_domain = "['&', ('customer_rank', '>', 0), ('state', '=', 'confirmed')]"
        domain = self.sync_config._parse_sync_filter()
        self.assertEqual(len(domain), 3)
        self.assertIn('&', domain)
        
        _logger.info("[TEST] Valid domain parsing: PASSED")
    
    def test_02_parse_invalid_domain(self):
        """Test parsing invalid domain raises ValidationError"""
        _logger.info("[TEST] Testing invalid domain parsing")
        
        # Test invalid syntax
        self.sync_config.sync_filter_domain = "not a valid domain"
        with self.assertRaises(ValidationError):
            self.sync_config._parse_sync_filter()
        
        # Test non-list domain
        self.sync_config.sync_filter_domain = "{'key': 'value'}"
        with self.assertRaises(ValidationError):
            self.sync_config._parse_sync_filter()
        
        _logger.info("[TEST] Invalid domain parsing: PASSED")
    
    def test_03_pretty_print_filter(self):
        """Test human-readable filter display"""
        _logger.info("[TEST] Testing pretty print filter")
        
        # Test simple filter
        self.sync_config.sync_filter_domain = "[('customer_rank', '>', 0)]"
        display = self.sync_config._pretty_print_filter()
        self.assertIn('customer_rank', display)
        self.assertIn('greater than', display)
        
        # Test empty filter
        self.sync_config.sync_filter_domain = ""
        display = self.sync_config._pretty_print_filter()
        self.assertIn('No filter', display)
        
        _logger.info("[TEST] Pretty print filter: PASSED")
    
    def test_04_compute_sync_filter_display(self):
        """Test computed field for filter display"""
        _logger.info("[TEST] Testing computed filter display")
        
        self.sync_config.sync_filter_domain = "[('customer_rank', '>', 0)]"
        self.sync_config._compute_sync_filter_display()
        
        self.assertTrue(self.sync_config.sync_filter_display)
        self.assertIn('customer_rank', self.sync_config.sync_filter_display)
        
        _logger.info("[TEST] Computed filter display: PASSED")
    
    def test_05_quick_filter_presets(self):
        """Test quick filter preset actions"""
        _logger.info("[TEST] Testing quick filter presets")
        
        # Test confirmed customers filter
        self.sync_config.action_set_filter_confirmed_customers()
        self.assertIn('customer_rank', self.sync_config.sync_filter_domain)
        
        # Test stage filter
        self.sync_config.action_set_filter_by_stage()
        self.assertIn('stage_id', self.sync_config.sync_filter_domain)
        
        # Test team filter
        self.sync_config.action_set_filter_by_team()
        self.assertIn('x_authorized_team_ids', self.sync_config.sync_filter_domain)
        
        # Test brand filter
        self.sync_config.action_set_filter_by_brand()
        self.assertIn('existingbrand_ids', self.sync_config.sync_filter_domain)
        
        _logger.info("[TEST] Quick filter presets: PASSED")
    
    def test_06_empty_filter(self):
        """Test empty filter returns empty list"""
        _logger.info("[TEST] Testing empty filter")
        
        self.sync_config.sync_filter_domain = ""
        domain = self.sync_config._parse_sync_filter()
        self.assertEqual(domain, [])
        
        self.sync_config.sync_filter_domain = False
        domain = self.sync_config._parse_sync_filter()
        self.assertEqual(domain, [])
        
        _logger.info("[TEST] Empty filter: PASSED")
    
    def test_07_operator_validation(self):
        """Test that only allowed operators are accepted"""
        _logger.info("[TEST] Testing operator validation")
        
        # Valid operators should work
        valid_operators = ['=', '!=', '>', '<', '>=', '<=', 'in', 'not in', 'like', 'ilike']
        for op in valid_operators:
            self.sync_config.sync_filter_domain = f"[('field', '{op}', 'value')]"
            try:
                domain = self.sync_config._parse_sync_filter()
                self.assertTrue(True, f"Operator {op} should be valid")
            except ValidationError:
                self.fail(f"Operator {op} should be valid but raised ValidationError")
        
        _logger.info("[TEST] Operator validation: PASSED")
    
    def test_08_domain_length_limit(self):
        """Test domain length limit (DoS prevention)"""
        _logger.info("[TEST] Testing domain length limit")
        
        # Create a very long domain (>1000 chars)
        long_domain = "[" + ", ".join([f"('field{i}', '=', 'value{i}')" for i in range(100)]) + "]"
        self.sync_config.sync_filter_domain = long_domain
        
        with self.assertRaises(ValidationError):
            self.sync_config._parse_sync_filter()
        
        _logger.info("[TEST] Domain length limit: PASSED")
    
    def test_09_logical_operators(self):
        """Test logical operators in domain"""
        _logger.info("[TEST] Testing logical operators")
        
        # Test AND operator
        self.sync_config.sync_filter_domain = "['&', ('field1', '=', 'val1'), ('field2', '=', 'val2')]"
        domain = self.sync_config._parse_sync_filter()
        self.assertIn('&', domain)
        
        # Test OR operator
        self.sync_config.sync_filter_domain = "['|', ('field1', '=', 'val1'), ('field2', '=', 'val2')]"
        domain = self.sync_config._parse_sync_filter()
        self.assertIn('|', domain)
        
        # Test NOT operator
        self.sync_config.sync_filter_domain = "['!', ('field1', '=', 'val1')]"
        domain = self.sync_config._parse_sync_filter()
        self.assertIn('!', domain)
        
        _logger.info("[TEST] Logical operators: PASSED")
    
    def test_10_default_filter_value(self):
        """Test that new configs have default filter"""
        _logger.info("[TEST] Testing default filter value")
        
        new_config = self.env['sync.central.config'].create({
            'name': 'New Test Hub',
            'url': 'https://new-hub.example.com',
            'db_name': 'new_db',
            'username': 'new_user',
            'api_key': 'new_key_123',
        })
        
        # Should have default filter
        self.assertTrue(new_config.sync_filter_domain)
        self.assertIn('customer_rank', new_config.sync_filter_domain)
        
        _logger.info("[TEST] Default filter value: PASSED")


class TestPhase2Migration(TransactionCase):
    """Test cases for Phase 2: Database migration"""
    
    def test_01_sync_filter_columns_exist(self):
        """Test that sync filter columns exist in database"""
        _logger.info("[TEST] Testing sync filter columns existence")
        
        self.env.cr.execute("""
            SELECT column_name 
            FROM information_schema.columns 
            WHERE table_name='sync_central_config' 
            AND column_name IN ('sync_filter_domain', 'sync_filter_display')
        """)
        columns = [row[0] for row in self.env.cr.fetchall()]
        
        self.assertIn('sync_filter_domain', columns)
        self.assertIn('sync_filter_display', columns)
        
        _logger.info("[TEST] Sync filter columns exist: PASSED")
    
    def test_02_partner_timestamp_column_exists(self):
        """Test that x_last_sync_date column exists in res_partner"""
        _logger.info("[TEST] Testing x_last_sync_date column existence")
        
        self.env.cr.execute("""
            SELECT column_name 
            FROM information_schema.columns 
            WHERE table_name='res_partner' 
            AND column_name='x_last_sync_date'
        """)
        result = self.env.cr.fetchone()
        
        self.assertIsNotNone(result)
        self.assertEqual(result[0], 'x_last_sync_date')
        
        _logger.info("[TEST] x_last_sync_date column exists: PASSED")
    
    def test_03_performance_indexes_exist(self):
        """Test that performance indexes were created"""
        _logger.info("[TEST] Testing performance indexes")
        
        expected_indexes = [
            'res_partner_x_hub_id_idx',
            'res_partner_x_source_idx',
            'res_partner_x_last_sync_date_idx',
            'res_partner_parent_source_idx',
        ]
        
        for index_name in expected_indexes:
            self.env.cr.execute("""
                SELECT indexname 
                FROM pg_indexes 
                WHERE tablename='res_partner' 
                AND indexname=%s
            """, (index_name,))
            result = self.env.cr.fetchone()
            
            self.assertIsNotNone(result, f"Index {index_name} should exist")
        
        _logger.info("[TEST] Performance indexes exist: PASSED")
