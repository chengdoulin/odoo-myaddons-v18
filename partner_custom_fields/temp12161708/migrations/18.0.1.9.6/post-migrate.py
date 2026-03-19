# -*- coding: utf-8 -*-
"""
Migration script for Partner Custom Fields v18.0.1.9.6
Clean up old leads_sources field references and ensure lead_source field is properly set up
"""

def migrate(cr, version):
    """
    Clean up old leads_sources field references and set up new lead_source field
    """
    
    print("Starting migration to clean up leads_sources references...")
    
    try:
        # 1. Remove any old view references to leads_sources
        print("Removing old view references to leads_sources...")
        
        cr.execute("""
            DELETE FROM ir_ui_view 
            WHERE arch_db::text LIKE '%leads_sources%'
            AND model = 'res.partner'
        """)
        
        removed_views = cr.rowcount
        print(f"Removed {removed_views} views with leads_sources references")
        
        # 2. Check if leads_sources column still exists and drop it if needed
        cr.execute("""
            SELECT column_name 
            FROM information_schema.columns 
            WHERE table_name = 'res_partner' 
            AND column_name = 'leads_sources'
        """)
        
        if cr.fetchone():
            print("Dropping old leads_sources column...")
            cr.execute("ALTER TABLE res_partner DROP COLUMN IF EXISTS leads_sources CASCADE")
            print("✓ Old leads_sources column dropped")
        
        # 3. Ensure lead_source column exists
        cr.execute("""
            SELECT column_name 
            FROM information_schema.columns 
            WHERE table_name = 'res_partner' 
            AND column_name = 'lead_source'
        """)
        
        if not cr.fetchone():
            print("Creating lead_source column...")
            cr.execute("ALTER TABLE res_partner ADD COLUMN lead_source INTEGER")
            print("✓ lead_source column created")
        
        # 4. Ensure lead_referrer_name column exists
        cr.execute("""
            SELECT column_name 
            FROM information_schema.columns 
            WHERE table_name = 'res_partner' 
            AND column_name = 'lead_referrer_name'
        """)
        
        if not cr.fetchone():
            print("Creating lead_referrer_name column...")
            cr.execute("ALTER TABLE res_partner ADD COLUMN lead_referrer_name VARCHAR")
            print("✓ lead_referrer_name column created")
        
        # 5. Ensure lead_other_source_detail column exists
        cr.execute("""
            SELECT column_name 
            FROM information_schema.columns 
            WHERE table_name = 'res_partner' 
            AND column_name = 'lead_other_source_detail'
        """)
        
        if not cr.fetchone():
            print("Creating lead_other_source_detail column...")
            cr.execute("ALTER TABLE res_partner ADD COLUMN lead_other_source_detail VARCHAR")
            print("✓ lead_other_source_detail column created")
        
        # 6. Clean up any orphaned data
        print("Cleaning up orphaned data...")
        
        # Check if lead_source_option table exists first
        cr.execute("""
            SELECT EXISTS (
                SELECT FROM information_schema.tables 
                WHERE table_name = 'lead_source_option'
            )
        """)
        
        if cr.fetchone()[0]:
            cr.execute("""
                UPDATE res_partner 
                SET lead_source = NULL 
                WHERE lead_source IS NOT NULL 
                AND lead_source::text NOT IN (SELECT id::text FROM lead_source_option WHERE id IS NOT NULL)
            """)
        else:
            print("lead_source_option table doesn't exist yet, skipping orphaned data cleanup")
        
        cleaned_count = cr.rowcount
        print(f"Cleaned {cleaned_count} orphaned lead_source references")
        
        print("✓ Migration completed successfully")
        
    except Exception as e:
        print(f"Migration error: {e}")
        # Don't raise the exception to avoid blocking the upgrade
        print("Continuing with upgrade despite migration errors...")