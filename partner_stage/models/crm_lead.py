# Copyright 2021 Open Source Integrators
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).

from odoo import _, fields, models
from odoo.exceptions import UserError


class CrmLead(models.Model):
    _inherit = "crm.lead"

    partner_id = fields.Many2one(
        comodel_name='res.partner',
        string="Customer",
        domain="[('is_customer', '=', True)]",
        context={'default_is_customer': True}
    )

    def action_set_won(self):
        """Check partner stage before marking opportunity as won"""
        for lead in self:
            if lead.partner_id and lead.partner_id.state != "confirmed":
                raise UserError(
                    _(
                        "The customer '%s' must be in 'Active' stage to mark the opportunity as won!"
                    )
                    % lead.partner_id.name
                )
        return super().action_set_won()
