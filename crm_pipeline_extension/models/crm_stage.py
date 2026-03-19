# -*- coding: utf-8 -*-
from odoo import fields, models


class CrmStage(models.Model):
    _inherit = 'crm.stage'

    is_overdue_stage = fields.Boolean(
        string='Is Overdue Stage',
        default=False,
        help='标记此阶段为DueDate（过期）阶段'
    )
