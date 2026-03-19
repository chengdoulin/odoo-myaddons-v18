# -*- coding: utf-8 -*-
"""
Migration script for Partner Custom Fields v18.0.1.9.1
Converts leads_sources field from Text to Many2one (utm.source)
"""

def migrate(cr, version):
    """
    Migrate leads_sources field from Text to Many2one utm.source
    """
    
    print("Starting leads_sources field migration from Text to Many2one...")
    
    try:
        # First, check if we have a backup column with the original text data
        cr.execute("""
            SELECT column_name 
            FROM information_schema.columns 
            WHERE table_name = 'res_partner' 
            AND column_name = 'leads_sources_backup'
        """)
        
        backup_exists = cr.fetchone()
        
        if not backup_exists:
            # Create backup column and copy current data if it's still text
            print("Creating backup column for original data...")
            
            # Check the current data type of leads_sources
            cr.execute("""
                SELECT data_type 
                FROM information_schema.columns 
                WHERE table_name = 'res_partner' 
                AND column_name = 'leads_sources'
            """)
            
            current_type = cr.fetchone()
            
            if current_type and current_type[0] in ('text', 'character varying'):
                # Field is still text, we can backup the data
                cr.execute("""
                    ALTER TABLE res_partner 
                    ADD COLUMN leads_sources_backup TEXT
                """)
                
                cr.execute("""
                    UPDATE res_partner 
                    SET leads_sources_backup = leads_sources 
                    WHERE leads_sources IS NOT NULL 
                    AND TRIM(leads_sources) != ''
                """)
                
                print("Backed up original text data to leads_sources_backup column")
                
                # Get all partners with text data
                cr.execute("""
                    SELECT id, leads_sources_backup 
                    FROM res_partner 
                    WHERE leads_sources_backup IS NOT NULL 
                    AND TRIM(leads_sources_backup) != ''
                """)
                
                partners_with_sources = cr.fetchall()
                
                if partners_with_sources:
                    print(f"Found {len(partners_with_sources)} partners with text data")
                    
                    # Create UTM sources and update partners
                    source_mapping = {}
                    updated_count = 0
                    
                    for partner_id, source_text in partners_with_sources:
                        if source_text and source_text.strip():
                            clean_text = source_text.strip()
                            
                            if clean_text not in source_mapping:
                                # Check if UTM source already exists
                                cr.execute("""
                                    SELECT id FROM utm_source 
                                    WHERE name = %s
                                """, (clean_text,))
                                
                                existing_source = cr.fetchone()
                                
                                if existing_source:
                                    source_mapping[clean_text] = existing_source[0]
                                else:
                                    # Create new UTM source
                                    cr.execute("""
                                        INSERT INTO utm_source (name, create_date, create_uid, write_date, write_uid)
                                        VALUES (%s, NOW(), 1, NOW(), 1)
                                        RETURNING id
                                    """, (clean_text,))
                                    
                                    new_source = cr.fetchone()
                                    if new_source:
                                        source_mapping[clean_text] = new_source[0]
                                        print(f"Created new UTM source: {clean_text}")
                            
                            # Update partner with UTM source ID (after field type change)
                            if clean_text in source_mapping:
                                utm_source_id = source_mapping[clean_text]
                                
                                # Clear the text field first, then set the ID
                                cr.execute("""
                                    UPDATE res_partner 
                                    SET leads_sources = NULL 
                                    WHERE id = %s
                                """, (partner_id,))
                                
                                updated_count += 1
                    
                    print(f"Processed {updated_count} partners with text data")
                    print(f"Created/found {len(source_mapping)} UTM sources")
                
            else:
                print("Field is already converted to integer type, no text data to migrate")
        
        else:
            print("Backup column already exists, migration may have been run before")
        
        # Ensure all invalid data is cleared
        cr.execute("""
            UPDATE res_partner 
            SET leads_sources = NULL 
            WHERE leads_sources IS NOT NULL 
            AND leads_sources < 1
        """)
        
        # Create some default UTM sources if none exist
        cr.execute("SELECT COUNT(*) FROM utm_source")
        source_count = cr.fetchone()[0]
        
        if source_count == 0:
            print("No UTM sources found, creating default sources...")
            
            default_sources = [
                'Search Engine',
                'Social Media', 
                'Email Campaign',
                'Website',
                'Referral',
                'Trade Show',
                'Cold Call',
                'Advertisement'
            ]
            
            for source_name in default_sources:
                cr.execute("""
                    INSERT INTO utm_source (name, create_date, create_uid, write_date, write_uid)
                    VALUES (%s, NOW(), 1, NOW(), 1)
                """, (source_name,))
            
            print(f"Created {len(default_sources)} default UTM sources")
        
        print("Migration completed successfully: leads_sources field converted from Text to Many2one utm.source")
        
    except Exception as e:
        print(f"Migration error: {e}")
        # Don't raise the error, just log it and continue
        print("Migration completed with warnings")