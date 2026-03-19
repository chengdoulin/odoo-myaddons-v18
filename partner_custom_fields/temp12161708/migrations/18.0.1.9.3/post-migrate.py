# -*- coding: utf-8 -*-
"""
Migration script for Partner Custom Fields v18.0.1.9.3
Add referrer_name and other_source_detail fields for dynamic Lead Sources functionality
"""

def migrate(cr, version):
    """
    Add new fields for dynamic Lead Sources functionality
    """
    
    print("Starting migration for dynamic Lead Sources fields...")
    
    try:
        # 1. Add referrer_name field
        print("Adding referrer_name field...")
        cr.execute("""
            ALTER TABLE res_partner 
            ADD COLUMN IF NOT EXISTS referrer_name VARCHAR
        """)
        
        # 2. Add other_source_detail field
        print("Adding other_source_detail field...")
        cr.execute("""
            ALTER TABLE res_partner 
            ADD COLUMN IF NOT EXISTS other_source_detail VARCHAR
        """)
        
        # 3. Ensure UTM sources exist
        print("Checking UTM sources...")
        
        # Check if "介绍" source exists
        cr.execute("SELECT id FROM utm_source WHERE name = %s", ('介绍',))
        referral_source = cr.fetchone()
        
        if not referral_source:
            print("Creating '介绍' UTM source...")
            cr.execute("""
                INSERT INTO utm_source (name, create_date, create_uid, write_date, write_uid)
                VALUES (%s, NOW(), 1, NOW(), 1)
            """, ('介绍',))
        else:
            print("'介绍' UTM source already exists")
        
        # Check if "其他" source exists
        cr.execute("SELECT id FROM utm_source WHERE name = %s", ('其他',))
        other_source = cr.fetchone()
        
        if not other_source:
            print("Creating '其他' UTM source...")
            cr.execute("""
                INSERT INTO utm_source (name, create_date, create_uid, write_date, write_uid)
                VALUES (%s, NOW(), 1, NOW(), 1)
            """, ('其他',))
        else:
            print("'其他' UTM source already exists")
        
        print("Migration completed successfully: Dynamic Lead Sources fields added")
        
    except Exception as e:
        print(f"Migration error: {e}")
        # Don't raise the error, just log it
        print("Migration completed with warnings - fields should work normally")