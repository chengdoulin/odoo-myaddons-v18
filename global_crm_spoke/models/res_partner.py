# -*- coding: utf-8 -*-

import logging

from odoo import models, fields

_logger = logging.getLogger(__name__)


# -*- coding: utf-8 -*-

import logging

from odoo import models, fields

_logger = logging.getLogger(__name__)


class ResPartner(models.Model):
    """
    Extension of res.partner model to support CRM synchronization.

    Adds fields to track synchronization source and implement field locking
    for partners synchronized from the central hub.
    """

    _inherit = 'res.partner'

    # ========== Fields ==========

    x_source = fields.Selection(
        [
            ('local', 'Local'),
            ('central_hub', 'Central Hub'),
        ],
        string='Data Source',
        default='local',
        help='Indicates whether this partner was created locally or synchronized from central hub'
    )

    x_hub_id = fields.Integer(
        string='Hub Record ID',
        help='ID of the corresponding partner record on the central hub server'
    )
    
    x_last_sync_date = fields.Datetime(
        string='Last Sync Date',
        readonly=True,
        help='Timestamp when this record was last synchronized from central hub'
    )

    x_last_sync_date = fields.Datetime(
        string='Last Sync Date',
        readonly=True,
        help='Timestamp when this record was last synchronized from central hub'
    )


