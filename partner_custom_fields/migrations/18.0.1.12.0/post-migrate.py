# -*- coding: utf-8 -*-

def migrate(cr, version):
    """
    Migration script for version 18.0.1.12.0
    Add new Lead Source dynamic fields
    """
    
    # Add leadsource_introducer field
    cr.execute("""
        ALTER TABLE res_partner 
        ADD COLUMN IF NOT EXISTS leadsource_introducer VARCHAR;
    """)
    
    # Add leadsource_other_detail field  
    cr.execute("""
        ALTER TABLE res_partner 
        ADD COLUMN IF NOT EXISTS leadsource_other_detail VARCHAR;
    """)
    
    # Add comments for the new fields
    cr.execute("""
        COMMENT ON COLUMN res_partner.leadsource_introducer 
        IS 'Name of the person who introduced this lead';
    """)
    
    cr.execute("""
        COMMENT ON COLUMN res_partner.leadsource_other_detail 
        IS 'Details about other lead source';
    """)
    
    print("Migration 18.0.1.12.0: Added Lead Source dynamic fields successfully")