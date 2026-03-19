# Copyright 2024 Open Source Integrators
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).

import logging

_logger = logging.getLogger(__name__)


def migrate(cr, version):
    """
    Migration script for version 18.0.1.3.0
    
    This migration adds smart default values for is_customer and is_vendor
    based on the context (CRM, Sales, Purchase).
    
    No data migration needed - this is a feature enhancement.
    """
    _logger.info("Starting migration to version 18.0.1.3.0")
    _logger.info(
        "Added smart default values for is_customer and is_vendor fields "
        "based on creation context (CRM/Sales/Purchase)"
    )
    _logger.info("Migration to version 18.0.1.3.0 completed successfully")
