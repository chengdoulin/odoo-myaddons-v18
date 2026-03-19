# -*- coding: utf-8 -*-

def migrate(cr, version):
    """
    Migrate existing competitor data from old fields to new fields
    """
    # Migrate competitor_name to competitor_name1
    cr.execute("""
        UPDATE res_partner 
        SET competitor_name1 = competitor_name 
        WHERE competitor_name IS NOT NULL AND competitor_name != ''
    """)
    
    # Migrate competitor_backgroud to competitor_background1
    cr.execute("""
        UPDATE res_partner 
        SET competitor_background1 = competitor_backgroud 
        WHERE competitor_backgroud IS NOT NULL AND competitor_backgroud != ''
    """)
    
    # Migrate store_visit_date to competitor_store_visit1 (convert date to text)
    cr.execute("""
        UPDATE res_partner 
        SET competitor_store_visit1 = store_visit_date::text 
        WHERE store_visit_date IS NOT NULL
    """)