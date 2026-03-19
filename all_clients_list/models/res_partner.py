# -*- coding: utf-8 -*-
from odoo import models, fields, api, SUPERUSER_ID


class ResPartner(models.Model):
    _inherit = 'res.partner'
    
    @api.model
    def search_read(self, domain=None, fields=None, offset=0, limit=None, order=None, **read_kwargs):
        """
        Override search_read to bypass multi-company rule for All Clients view.
        """
        if self._context.get('all_clients_view'):
            # Use with_user(SUPERUSER_ID) to bypass all record rules
            return super(ResPartner, self.with_user(SUPERUSER_ID)).search_read(
                domain=domain, fields=fields, offset=offset, limit=limit, order=order, **read_kwargs
            )
        return super(ResPartner, self).search_read(
            domain=domain, fields=fields, offset=offset, limit=limit, order=order, **read_kwargs
        )
    
    @api.model
    def search(self, args, offset=0, limit=None, order=None, **kwargs):
        """
        Override search to bypass multi-company rule for All Clients view.
        """
        if self._context.get('all_clients_view'):
            return super(ResPartner, self.with_user(SUPERUSER_ID)).search(
                args, offset=offset, limit=limit, order=order, **kwargs
            )
        return super(ResPartner, self).search(
            args, offset=offset, limit=limit, order=order, **kwargs
        )
    
    def read(self, fields=None, load='_classic_read', **kwargs):
        """
        Override read to bypass multi-company rule for All Clients view.
        """
        if self._context.get('all_clients_view'):
            return super(ResPartner, self.with_user(SUPERUSER_ID)).read(fields=fields, load=load, **kwargs)
        return super(ResPartner, self).read(fields=fields, load=load, **kwargs)
