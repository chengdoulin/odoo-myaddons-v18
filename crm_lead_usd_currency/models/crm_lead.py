# Copyright 2018 Camptocamp SA
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl.html)

from odoo import api, fields, models


class CrmLead(models.Model):
    _inherit = "crm.lead"

    customer_currency_id = fields.Many2one(
        string="Opportunity Currency",
        comodel_name="res.currency",
        default=lambda self: self.env.company.currency_id,
    )
    amount_customer_currency = fields.Monetary(
        string="Opportunity Value",
        currency_field="customer_currency_id",
    )
    is_same_currency = fields.Boolean(
        string="Same currency",
        compute="_compute_is_same_currency",
    )
    currency_usd_id = fields.Many2one(
        string="USD Currency",
        comodel_name="res.currency",
        default=lambda self: self.env.ref('base.USD'),
    )
    amount_usd = fields.Monetary(
        string="Amount (USD)",
        currency_field="currency_usd_id",
        compute="_compute_amount_usd",
        store=True,
    )

    @api.onchange("customer_currency_id", "amount_customer_currency")
    def _onchange_currency(self):
        self.expected_revenue = self.get_revenue_in_company_currency()

    def get_revenue_in_company_currency(self):
        """Compute the expected revenue in the company currency.

        If the customer currency is different than the company currency,
        the expected revenue is computed in the company currency.
        """
        self.ensure_one()
        if self.is_same_currency:
            return self.expected_revenue
        return self.customer_currency_id._convert(
            self.amount_customer_currency or 0,
            self.company_currency,
            self.env.company,
            fields.Datetime.now(),
        )

    @api.depends("customer_currency_id", "company_currency")
    def _compute_is_same_currency(self):
        for lead in self:
            lead.is_same_currency = lead.customer_currency_id == (
                lead.company_currency or self.env.company.currency_id
            )

    @api.depends("amount_customer_currency", "customer_currency_id")
    def _compute_amount_usd(self):
        """计算USD金额 - 如果客户币种是USD则直接使用，否则转换"""
        usd_currency = self.env.ref('base.USD')
        for lead in self:
            if not lead.amount_customer_currency:
                lead.amount_usd = 0.0
            elif lead.customer_currency_id == usd_currency:
                lead.amount_usd = lead.amount_customer_currency
            else:
                lead.amount_usd = lead.customer_currency_id._convert(
                    lead.amount_customer_currency or 0,
                    usd_currency,
                    lead.env.company,
                    fields.Datetime.now(),
                )
