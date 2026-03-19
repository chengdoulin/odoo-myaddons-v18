# -*- coding: utf-8 -*-

import logging
from odoo import api, SUPERUSER_ID

_logger = logging.getLogger(__name__)


def pre_init_hook(env_or_cr):
    """
    Pre-initialization hook for module upgrade.
    
    This hook runs BEFORE the module is loaded and:
    - Adds new columns to database if they don't exist
    - Sets default values for new columns
    
    Note: This only runs during UPGRADE, not initial installation.
    
    Args:
        env_or_cr: Database cursor or Environment object (Odoo 18 compatibility)
    """
    # Handle both cursor and environment objects
    if hasattr(env_or_cr, 'cr'):
        # It's an Environment object
        cr = env_or_cr.cr
    else:
        # It's a cursor
        cr = env_or_cr
    
    _logger.info("[MIGRATION] Running pre_init_hook for global_crm_spoke")
    
    # Check if sync_central_config table exists (only run during upgrade, not initial install)
    cr.execute("""
        SELECT EXISTS (
            SELECT FROM information_schema.tables 
            WHERE table_name = 'sync_central_config'
        )
    """)
    table_exists = cr.fetchone()[0]
    
    if not table_exists:
        _logger.info("[MIGRATION] sync_central_config table does not exist yet. Skipping pre_init_hook (initial installation).")
        return
    
    _logger.info("[MIGRATION] sync_central_config table exists. Running migration...")
    
    # Check and add sync_filter_domain column
    cr.execute("""
        SELECT column_name 
        FROM information_schema.columns 
        WHERE table_name='sync_central_config' 
        AND column_name='sync_filter_domain'
    """)
    if not cr.fetchone():
        _logger.info("[MIGRATION] Adding sync_filter_domain column")
        cr.execute("""
            ALTER TABLE sync_central_config 
            ADD COLUMN sync_filter_domain TEXT
        """)
        cr.execute("""
            UPDATE sync_central_config 
            SET sync_filter_domain = '[("customer_rank", ">", 0)]'
            WHERE sync_filter_domain IS NULL
        """)
        _logger.info("[MIGRATION] sync_filter_domain column added with default value")
    else:
        _logger.info("[MIGRATION] sync_filter_domain column already exists")
    
    # Check and add sync_filter_display column
    cr.execute("""
        SELECT column_name 
        FROM information_schema.columns 
        WHERE table_name='sync_central_config' 
        AND column_name='sync_filter_display'
    """)
    if not cr.fetchone():
        _logger.info("[MIGRATION] Adding sync_filter_display column")
        cr.execute("""
            ALTER TABLE sync_central_config 
            ADD COLUMN sync_filter_display TEXT
        """)
        _logger.info("[MIGRATION] sync_filter_display column added")
    else:
        _logger.info("[MIGRATION] sync_filter_display column already exists")
    
    # Check if res_partner table exists
    cr.execute("""
        SELECT EXISTS (
            SELECT FROM information_schema.tables 
            WHERE table_name = 'res_partner'
        )
    """)
    partner_table_exists = cr.fetchone()[0]
    
    if partner_table_exists:
        # Check and add x_last_sync_date column to res_partner
        cr.execute("""
            SELECT column_name 
            FROM information_schema.columns 
            WHERE table_name='res_partner' 
            AND column_name='x_last_sync_date'
        """)
        if not cr.fetchone():
            _logger.info("[MIGRATION] Adding x_last_sync_date column to res_partner")
            cr.execute("""
                ALTER TABLE res_partner 
                ADD COLUMN x_last_sync_date TIMESTAMP WITHOUT TIME ZONE
            """)
            _logger.info("[MIGRATION] x_last_sync_date column added")
        else:
            _logger.info("[MIGRATION] x_last_sync_date column already exists")
    
    _logger.info("[MIGRATION] pre_init_hook completed successfully")


def post_init_hook(env_or_cr, registry=None):
    """
    Post-initialization hook for module upgrade.
    
    This hook runs AFTER the module is loaded and:
    - Populates default values for existing records
    - Creates database indexes for performance
    - Validates data integrity
    
    Note: Safe to run on both initial installation and upgrades.
    
    Args:
        env_or_cr: Database cursor or Environment object (Odoo 18 compatibility)
        registry: Odoo registry (optional, for backward compatibility)
    """
    _logger.info("[MIGRATION] Running post_init_hook for global_crm_spoke")
    
    # Handle both cursor and environment objects
    if hasattr(env_or_cr, 'cr'):
        # It's an Environment object (Odoo 18+)
        env = env_or_cr
        cr = env.cr
    else:
        # It's a cursor (older Odoo versions)
        cr = env_or_cr
        env = api.Environment(cr, SUPERUSER_ID, {})
    
    # 1. Set default sync_filter_domain for existing configs (only if they exist)
    try:
        configs = env['sync.central.config'].search([('sync_filter_domain', '=', False)])
        if configs:
            _logger.info(f"[MIGRATION] Setting default sync_filter_domain for {len(configs)} configs")
            configs.write({'sync_filter_domain': "[('customer_rank', '>', 0)]"})
    except Exception as e:
        _logger.info(f"[MIGRATION] Skipping sync_filter_domain default (likely initial install): {e}")
    
    # 2. Populate x_last_sync_date for existing synced partners
    try:
        cr.execute("""
            SELECT id, last_sync_date 
            FROM sync_central_config 
            WHERE last_sync_date IS NOT NULL
        """)
        for config_id, last_sync_date in cr.fetchall():
            cr.execute("""
                UPDATE res_partner 
                SET x_last_sync_date = %s
                WHERE x_source = 'central_hub' 
                AND x_last_sync_date IS NULL
            """, (last_sync_date,))
            updated_count = cr.rowcount
            if updated_count > 0:
                _logger.info(f"[MIGRATION] Set x_last_sync_date for {updated_count} partners from config {config_id}")
    except Exception as e:
        _logger.info(f"[MIGRATION] Skipping x_last_sync_date population (likely initial install): {e}")
    
    # 3. Check for synced partners missing x_hub_id (data integrity warning)
    try:
        cr.execute("""
            SELECT COUNT(*) 
            FROM res_partner 
            WHERE x_source = 'central_hub' 
            AND x_hub_id IS NULL
        """)
        missing_hub_id_count = cr.fetchone()[0]
        if missing_hub_id_count > 0:
            _logger.warning(
                f"[MIGRATION] Found {missing_hub_id_count} partners with x_source='central_hub' "
                f"but missing x_hub_id. These may cause duplicate records on next sync."
            )
    except Exception as e:
        _logger.info(f"[MIGRATION] Skipping x_hub_id check (likely initial install): {e}")
    
    # 4. Create performance indexes
    _logger.info("[MIGRATION] Creating performance indexes")
    
    # Index on x_hub_id (for fast matching)
    cr.execute("""
        SELECT indexname 
        FROM pg_indexes 
        WHERE tablename='res_partner' 
        AND indexname='res_partner_x_hub_id_idx'
    """)
    if not cr.fetchone():
        _logger.info("[MIGRATION] Creating index on res_partner.x_hub_id")
        cr.execute("""
            CREATE INDEX res_partner_x_hub_id_idx 
            ON res_partner(x_hub_id) 
            WHERE x_hub_id IS NOT NULL
        """)
    
    # Index on x_source (for filtering synced partners)
    cr.execute("""
        SELECT indexname 
        FROM pg_indexes 
        WHERE tablename='res_partner' 
        AND indexname='res_partner_x_source_idx'
    """)
    if not cr.fetchone():
        _logger.info("[MIGRATION] Creating index on res_partner.x_source")
        cr.execute("""
            CREATE INDEX res_partner_x_source_idx 
            ON res_partner(x_source) 
            WHERE x_source IS NOT NULL
        """)
    
    # Index on x_last_sync_date (for filtering by sync date)
    cr.execute("""
        SELECT indexname 
        FROM pg_indexes 
        WHERE tablename='res_partner' 
        AND indexname='res_partner_x_last_sync_date_idx'
    """)
    if not cr.fetchone():
        _logger.info("[MIGRATION] Creating index on res_partner.x_last_sync_date")
        cr.execute("""
            CREATE INDEX res_partner_x_last_sync_date_idx 
            ON res_partner(x_last_sync_date) 
            WHERE x_last_sync_date IS NOT NULL
        """)
    
    # Composite index on (parent_id, x_source) for child contact queries
    cr.execute("""
        SELECT indexname 
        FROM pg_indexes 
        WHERE tablename='res_partner' 
        AND indexname='res_partner_parent_source_idx'
    """)
    if not cr.fetchone():
        _logger.info("[MIGRATION] Creating composite index on res_partner(parent_id, x_source)")
        cr.execute("""
            CREATE INDEX res_partner_parent_source_idx 
            ON res_partner(parent_id, x_source) 
            WHERE parent_id IS NOT NULL
        """)
    
    _logger.info("[MIGRATION] post_init_hook completed successfully")
    
    # 5. Log migration summary
    cr.execute("""
        SELECT 
            COUNT(*) as total_partners,
            COUNT(CASE WHEN x_source = 'central_hub' THEN 1 END) as synced_partners,
            COUNT(CASE WHEN x_hub_id IS NOT NULL THEN 1 END) as with_hub_id,
            COUNT(CASE WHEN x_last_sync_date IS NOT NULL THEN 1 END) as with_sync_date
        FROM res_partner
    """)
    stats = cr.fetchone()
    _logger.info(
        f"[MIGRATION SUMMARY] "
        f"Total partners: {stats[0]}, "
        f"Synced: {stats[1]}, "
        f"With hub_id: {stats[2]}, "
        f"With sync_date: {stats[3]}"
    )
