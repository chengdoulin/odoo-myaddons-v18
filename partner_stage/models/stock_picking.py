# Copyright 2021 Open Source Integrators
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).

from odoo import _, models
from odoo.exceptions import UserError


class StockPicking(models.Model):
    _inherit = "stock.picking"

    def button_validate(self):
        """Check partner stage before validating stock picking"""
        for picking in self:
            if picking.partner_id and picking.partner_id.state != "confirmed":
                raise UserError(
                    _(
                        "The partner '%s' must be in 'Active' stage to validate the stock picking!"
                    )
                    % picking.partner_id.name
                )
        return super().button_validate()
