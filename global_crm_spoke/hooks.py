# -*- coding: utf-8 -*-

import logging

_logger = logging.getLogger(__name__)


def post_init_hook(env):
    """
    Post-installation hook to set up the cron job.
    
    This hook is called after the module is installed.
    It creates the scheduled action for automatic synchronization.
    """
    _logger.info("[POST INIT] Setting up cron job for global_crm_spoke")
    env['sync.central.config']._setup_cron_job()
    _logger.info("[POST INIT] Cron job setup completed")
