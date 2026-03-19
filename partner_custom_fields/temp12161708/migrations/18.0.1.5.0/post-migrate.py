# -*- coding: utf-8 -*-

def migrate(cr, version):
    """
    Migrate data for Opportunity Management changes in v1.5.0
    """
    # Note: No data migration needed for removed fields as they are kept as legacy fields
    # The fields are marked as deprecated but not removed from database
    
    try:
        # Create some default pricing expectation options if none exist
        # First check if the table exists
        cr.execute("""
            SELECT EXISTS (
                SELECT FROM information_schema.tables 
                WHERE table_name = 'pricing_expectation_option'
            )
        """)
        table_exists = cr.fetchone()[0]
        
        if table_exists:
            cr.execute("""
                SELECT COUNT(*) FROM pricing_expectation_option
            """)
            result = cr.fetchone()
            count = result[0] if result else 0
            
            if count == 0:
                # Insert default pricing expectation options
                default_options = [
                    ('Budget-friendly', 'Looking for cost-effective solutions'),
                    ('Mid-range', 'Balanced price and quality expectations'),
                    ('Premium', 'Willing to pay for high-quality products'),
                    ('Negotiable', 'Open to price discussions'),
                    ('Market competitive', 'Expects competitive market pricing')
                ]
                
                for name, description in default_options:
                    cr.execute("""
                        INSERT INTO pricing_expectation_option (name, description, create_date, write_date, create_uid, write_uid)
                        VALUES (%s, %s, NOW(), NOW(), 1, 1)
                    """, (name, description))
                    
    except Exception as e:
        # If there's any error, just log it and continue
        # The migration should not fail if pricing expectation options can't be created
        import logging
        _logger = logging.getLogger(__name__)
        _logger.warning("Could not create default pricing expectation options: %s", str(e))