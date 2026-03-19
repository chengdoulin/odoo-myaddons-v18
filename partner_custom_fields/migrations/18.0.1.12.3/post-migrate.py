# -*- coding: utf-8 -*-

def migrate(cr, version):
    """
    Migration script to update Lead Source option from 'Introduce' to 'Referral'
    """
    print("Starting migration to update Lead Source option...")
    
    # Update existing 'Introduce' option to 'Referral'
    cr.execute("""
        UPDATE lead_source_option 
        SET name = 'Referral' 
        WHERE name = 'Introduce'
    """)
    
    updated_count = cr.rowcount
    if updated_count > 0:
        print(f"Updated {updated_count} Lead Source option(s) from 'Introduce' to 'Referral'")
    else:
        print("No 'Introduce' options found to update")
    
    print("Migration completed successfully!")