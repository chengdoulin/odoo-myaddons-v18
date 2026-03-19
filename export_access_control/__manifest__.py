# Copyright 2025 Your Company - Your Name
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl.html).

{
    "name": "Export Access Control",
    "category": "Security",
    "version": "18.0.1.0.3",
    "depends": ["base_export_manager", "web"],
    "data": [
        "security/ir.model.access.csv",
        "security/security.xml",
        "views/export_access_control_views.xml",
        "views/ir_model_views.xml",
    ],
    # "assets": {
    #     "web.assets_backend": [
    #         "export_access_control/static/src/views/list/list_controller.esm.js",
    #     ],
    # },
    "author": "sander lin",
    "website": "https://www.kian.com.cn",
    "license": "AGPL-3",
    "installable": True,
    "application": False,
}
