# Copyright 2021 Open Source Integrators
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).

from odoo import _, fields, models
from odoo.exceptions import UserError


class PurchaseOrder(models.Model):
    _inherit = "purchase.order"

    partner_id = fields.Many2one(
        comodel_name='res.partner',
        string="Vendor",
        domain="[('is_vendor', '=', True)]",
        context={'default_is_vendor': True}
    )

    def button_confirm(self):
        """Check partner stage before confirming purchase order"""
        for order in self:
            if order.partner_id.state != "confirmed":
                raise UserError(
                    _(
                        "The supplier '%s' must be in 'Active' stage to confirm the purchase order!"
                    )
                    % order.partner_id.name
                )
        return super().button_confirm()
