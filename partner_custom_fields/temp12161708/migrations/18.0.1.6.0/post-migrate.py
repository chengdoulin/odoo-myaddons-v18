# -*- coding: utf-8 -*-

def migrate(cr, version):
    """
    Migrate data for Business Information and Credit & Risk Monitoring changes in v1.6.0
    """
    try:
        # Migrate risk_level to credit_assess_summary
        cr.execute("""
            UPDATE res_partner 
            SET credit_assess_summary = risk_level 
            WHERE risk_level IS NOT NULL
        """)
        
        # Create default buying pattern options if table exists and is empty
        cr.execute("""
            SELECT EXISTS (
                SELECT FROM information_schema.tables 
                WHERE table_name = 'buying_pattern_option'
            )
        """)
        table_exists = cr.fetchone()[0]
        
        if table_exists:
            cr.execute("SELECT COUNT(*) FROM buying_pattern_option")
            result = cr.fetchone()
            count = result[0] if result else 0
            
            if count == 0:
                # Insert default buying pattern options
                default_buying_patterns = [
                    ('Bulk Purchase', 'Prefers to buy in large quantities'),
                    ('Regular Orders', 'Consistent regular ordering pattern'),
                    ('Seasonal Purchase', 'Purchases based on seasonal needs'),
                    ('Just-in-Time', 'Orders only when needed'),
                    ('Project-based', 'Purchases for specific projects')
                ]
                
                for name, description in default_buying_patterns:
                    cr.execute("""
                        INSERT INTO buying_pattern_option (name, description, create_date, write_date, create_uid, write_uid)
                        VALUES (%s, %s, NOW(), NOW(), 1, 1)
                    """, (name, description))
        
        # Create default quality expectation options if table exists and is empty
        cr.execute("""
            SELECT EXISTS (
                SELECT FROM information_schema.tables 
                WHERE table_name = 'quality_expectation_option'
            )
        """)
        table_exists = cr.fetchone()[0]
        
        if table_exists:
            cr.execute("SELECT COUNT(*) FROM quality_expectation_option")
            result = cr.fetchone()
            count = result[0] if result else 0
            
            if count == 0:
                # Insert default quality expectation options
                default_quality_expectations = [
                    ('Basic Quality', 'Standard quality requirements'),
                    ('High Quality', 'Above average quality expectations'),
                    ('Premium Quality', 'Highest quality standards required'),
                    ('Certified Quality', 'Requires quality certifications'),
                    ('Custom Specifications', 'Specific custom quality requirements')
                ]
                
                for name, description in default_quality_expectations:
                    cr.execute("""
                        INSERT INTO quality_expectation_option (name, description, create_date, write_date, create_uid, write_uid)
                        VALUES (%s, %s, NOW(), NOW(), 1, 1)
                    """, (name, description))
                    
    except Exception as e:
        # If there's any error, just log it and continue
        import logging
        _logger = logging.getLogger(__name__)
        _logger.warning("Could not complete migration for v1.6.0: %s", str(e))