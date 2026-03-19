# -*- coding: utf-8 -*-
from odoo import api, fields, models


class ResConfigSettings(models.TransientModel):
    _inherit = 'res.config.settings'
    
    restrict_team_selection = fields.Boolean(
        string='Restrict Team Selection to User Teams',
        readonly=False,
        help='When enabled, users can only select sales teams they belong to when assigning Authorized Sales Teams.\n'
             'When disabled, users can select any sales team (useful during initial setup phase).'
    )
    
    def get_values(self):
        res = super(ResConfigSettings, self).get_values()
        params = self.env['ir.config_parameter'].sudo()
        restrict_selection = params.get_param('customer_access_control.restrict_team_selection', default='False')
        res.update(
            restrict_team_selection=(restrict_selection == 'True')
        )
        return res
    
    def set_values(self):
        super(ResConfigSettings, self).set_values()
        params = self.env['ir.config_parameter'].sudo()
        params.set_param('customer_access_control.restrict_team_selection', str(self.restrict_team_selection))

