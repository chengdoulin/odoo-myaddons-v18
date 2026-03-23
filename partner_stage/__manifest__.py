# Copyright 2021 Open Source Integrators
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html)

{
    "name": "Partner Stage",
    "summary": "Add lifecycle Stages to Partners with Customer/Vendor identification",
    "author": "Open Source Integrators, Odoo Community Association (OCA)",
    "website": "https://github.com/OCA/partner-contact",
    "category": "Sales/CRM",
    "version": "18.0.1.6.9",
    "license": "AGPL-3",
    "depends": ["contacts", "sale", "purchase", "stock", "account", "crm"],
    "data": [
        "security/partner_stage_security.xml",
        "security/ir.model.access.csv",
        "data/partner_stage_data.xml",
        "data/partner_required_field_data.xml",
        "data/partner_stage_actions.xml",
        "views/partner_required_field_views.xml",
        "views/res_partner_stage_views.xml",
        "views/res_partner_views.xml",
        "views/res_partner_context_views.xml",
        "views/res_partner_company_only_views.xml",
    ],
    "assets": {
        "web.assets_backend": [
            "partner_stage/static/src/scss/partner_stage.scss",
        ],
    },
    "post_init_hook": "post_init_hook",
    "installable": True,
    "maintainers": ["dreispt"],
}
