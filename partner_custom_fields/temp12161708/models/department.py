# -*- coding: utf-8 -*-
from odoo import models, fields, api


class PartnerDepartment(models.Model):
    _name = 'partner.department'
    _description = 'Partner Department'
    
    name = fields.Char(string='Department Name', required=True, translate=True)
    description = fields.Text(string='Description', translate=True)
