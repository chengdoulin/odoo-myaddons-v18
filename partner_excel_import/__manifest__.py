# -*- coding: utf-8 -*-

{
    "name": "Partner Excel Import/Export",
    "summary": "Import and export partners with child contacts from Excel",
    "version": "18.0.1.0.0",
    "category": "Sales/CRM",
    "author": "sander lin",
    "website": "https://www.kian.com.cn",
    "license": "AGPL-3",
    "depends": [
        "partner_stage",
        "web",
        "crm",
    ],
    "data": [
        "security/ir.model.access.csv",
        "views/res_partner_views.xml",
        "views/wizard_views.xml",
    ],
    "installable": True,
    "application": True,
}
