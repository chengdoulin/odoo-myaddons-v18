# Copyright 2025
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).

import logging

_logger = logging.getLogger(__name__)


def migrate(cr, version):
    """Set default colors for stages"""
    _logger.info("Migrating partner_stage: Setting default colors for stages")
    
    # Set color for Draft stage (blue/info)
    cr.execute("""
        UPDATE res_partner_stage
        SET color = 4
        WHERE state = 'draft'
    """)
    
    # Set color for Active stage (green/success)
    cr.execute("""
        UPDATE res_partner_stage
        SET color = 10
        WHERE state = 'confirmed'
    """)
    
    # Set color for Inactive stage (gray/muted)
    cr.execute("""
        UPDATE res_partner_stage
        SET color = 7
        WHERE state = 'cancel'
    """)
    
    _logger.info("Migration completed: Default colors set for stages")
