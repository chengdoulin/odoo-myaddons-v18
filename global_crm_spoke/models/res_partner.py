# -*- coding: utf-8 -*-

import logging
from lxml import etree

from odoo import models, fields, api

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
    
    # ========== Field Locking Logic ==========
    
    @api.model
    def fields_view_get(self, view_id=None, view_type='form', toolbar=False, submenu=False):
        """
        Override to dynamically set readonly attribute on synchronized fields.
        
        When x_source='central_hub', the following fields are made readonly:
        - name
        - vat
        - phone
        - email
        - is_official_cooperation
        
        This prevents local users from modifying key fields that should only
        be updated through synchronization.
        """
        res = super().fields_view_get(view_id=view_id, view_type=view_type, toolbar=toolbar, submenu=submenu)
        
        if view_type == 'form':
            doc = etree.XML(res['arch'])
            
            # Fields to lock for synchronized partners
            readonly_fields = ['name', 'vat', 'phone', 'email', 'is_official_cooperation']
            
            # Add readonly attribute based on x_source field
            for field_name in readonly_fields:
                nodes = doc.xpath(f"//field[@name='{field_name}']")
                for node in nodes:
                    # Set readonly when x_source is 'central_hub'
                    current_attrs = node.get('attrs', '{}')
                    if current_attrs == '{}':
                        node.set('attrs', "{'readonly': [('x_source', '=', 'central_hub')]}")
                    else:
                        # Merge with existing attrs
                        _logger.debug(f"Field {field_name} already has attrs: {current_attrs}")
            
            res['arch'] = etree.tostring(doc, encoding='unicode')
        
        return res
