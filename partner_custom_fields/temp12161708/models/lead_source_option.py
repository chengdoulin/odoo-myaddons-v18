# -*- coding: utf-8 -*-

from odoo import models, fields, api


class LeadSourceOption(models.Model):
    _name = 'lead.source.option'
    _description = 'Lead Source Options'
    _order = 'sequence, name'

    name = fields.Char(string='Name', required=True, translate=True)
    sequence = fields.Integer(string='Sequence', default=10)
    active = fields.Boolean(string='Active', default=True)
    
    _sql_constraints = [
        ('name_unique', 'UNIQUE(name)', 'Lead source option name must be unique!')
    ]