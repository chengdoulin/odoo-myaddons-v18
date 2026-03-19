# Copyright 2024 Open Source Integrators
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).

import logging

_logger = logging.getLogger(__name__)


def migrate(cr, version):
    """
    Migration script for version 18.0.1.2.0
    
    This migration adds is_customer and is_vendor fields to res.partner.
    If kian_customer_vendor module was previously installed, the data
    will be preserved automatically since the field names are the same.
    """
    _logger.info("Starting migration to version 18.0.1.2.0")
    
    # Check if kian_customer_vendor module exists and has data
    cr.execute("""
        SELECT EXISTS (
            SELECT 1 
            FROM ir_module_module 
            WHERE name = 'kian_customer_vendor' 
            AND state IN ('installed', 'to upgrade')
        )
    """)
    kian_installed = cr.fetchone()[0]
    
    if kian_installed:
        _logger.info(
            "kian_customer_vendor module detected. "
            "Data will be preserved automatically."
        )
        _logger.info(
            "You can safely uninstall kian_customer_vendor module after "
            "verifying that partner_stage is working correctly."
        )
    else:
        _logger.info(
            "kian_customer_vendor module not found. "
            "New is_customer and is_vendor fields added to res.partner."
        )
    
    _logger.info("Migration to version 18.0.1.2.0 completed successfully")
