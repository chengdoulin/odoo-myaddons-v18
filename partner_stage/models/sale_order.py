# Copyright 2021 Open Source Integrators
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).

from odoo import _, fields, models
from odoo.exceptions import UserError


class SaleOrder(models.Model):
    _inherit = "sale.order"

    partner_id = fields.Many2one(
        comodel_name='res.partner',
        string="Customer",
        domain="[('is_customer', '=', True)]",
        context={'default_is_customer': True}
    )

    def action_confirm(self):
        """Check partner stage before confirming sale order"""
        for order in self:
            if order.partner_id.state != "confirmed":
                raise UserError(
                    _(
                        "The customer '%s' must be in 'Active' stage to confirm the sale order!"
                    )
                    % order.partner_id.name
                )
        return super().action_confirm()
