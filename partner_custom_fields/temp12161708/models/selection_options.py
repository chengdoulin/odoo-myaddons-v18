# -*- coding: utf-8 -*-
from odoo import models, fields, api


class LastMileOption(models.Model):
    _name = 'last.mile.option'
    _description = 'Delivery Method'
    
    name = fields.Char(string='Option Name', required=True, translate=True)
    description = fields.Text(string='Description', translate=True)


class StoreTypeTrendOption(models.Model):
    _name = 'store.type.trend.option'
    _description = 'Store Type Trend Options'
    
    name = fields.Char(string='Option Name', required=True, translate=True)
    description = fields.Text(string='Description', translate=True)


class DecidesSpecOption(models.Model):
    _name = 'decides.spec.option'
    _description = 'Who Decides Specification Options'
    
    name = fields.Char(string='Option Name', required=True, translate=True)
    description = fields.Text(string='Description', translate=True)


class PartnerDepartment(models.Model):
    _name = 'partner.department'
    _description = 'Partner Department Options'
    
    name = fields.Char(string='Department Name', required=True, translate=True)
    description = fields.Text(string='Description', translate=True)


class PricingExpectationOption(models.Model):
    _name = 'pricing.expectation.option'
    _description = 'Pricing Expectation Options'
    
    name = fields.Char(string='Option Name', required=True, translate=True)
    description = fields.Text(string='Description', translate=True)


class BuyingPatternOption(models.Model):
    _name = 'buying.pattern.option'
    _description = 'Buying Pattern Options'
    
    name = fields.Char(string='Option Name', required=True, translate=True)
    description = fields.Text(string='Description', translate=True)


class QualityExpectationOption(models.Model):
    _name = 'quality.expectation.option'
    _description = 'Quality Expectation Options'
    
    name = fields.Char(string='Option Name', required=True, translate=True)
    description = fields.Text(string='Description', translate=True)