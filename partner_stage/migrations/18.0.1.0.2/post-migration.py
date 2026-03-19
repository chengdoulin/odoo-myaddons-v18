# Copyright 2025
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).

import logging

_logger = logging.getLogger(__name__)


def migrate(cr, version):
    """Update default stage from Active to Draft"""
    _logger.info("Migrating partner_stage: Setting Draft as default stage")
    
    # Remove default flag from all stages
    cr.execute("""
        UPDATE res_partner_stage
        SET is_default = FALSE
        WHERE is_default = TRUE
    """)
    
    # Set Draft stage as default
    cr.execute("""
        UPDATE res_partner_stage
        SET is_default = TRUE
        WHERE state = 'draft'
    """)
    
    _logger.info("Migration completed: Draft is now the default stage")
