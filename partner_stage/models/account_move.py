# Copyright 2021 Open Source Integrators
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).

from odoo import _, models
from odoo.exceptions import UserError


class AccountMove(models.Model):
    _inherit = "account.move"

    def action_post(self):
        """Check partner stage before posting invoice/bill"""
        for move in self:
            if move.partner_id and move.partner_id.state != "confirmed":
                if move.move_type in ("in_invoice", "in_refund"):
                    raise UserError(
                        _(
                            "The supplier '%s' must be in 'Active' stage to post the vendor bill!"
                        )
                        % move.partner_id.name
                    )
                elif move.move_type in ("out_invoice", "out_refund"):
                    raise UserError(
                        _(
                            "The customer '%s' must be in 'Active' stage to post the invoice!"
                        )
                        % move.partner_id.name
                    )
        return super().action_post()
