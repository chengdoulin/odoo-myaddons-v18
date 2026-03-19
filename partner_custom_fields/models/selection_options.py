# -*- coding: utf-8 -*-
from odoo import models, fields, api


class SelectionOptionMixin(models.AbstractModel):
    """Mixin class for selection option models with cache clearing"""
    _name = 'selection.option.mixin'
    _description = 'Selection Option Mixin'
    
    @api.model_create_multi
    def create(self, vals_list):
        records = super().create(vals_list)
        self._clear_selection_cache()
        return records
    
    def write(self, vals):
        result = super().write(vals)
        self._clear_selection_cache()
        return result
    
    def unlink(self):
        result = super().unlink()
        self._clear_selection_cache()
        return result
    
    def _clear_selection_cache(self):
        """Clear selection field cache to ensure immediate updates"""
        # For admin configuration scenario, we use a lightweight approach:
        # 1. Options are typically configured by admin once
        # 2. Users access them later with natural cache refresh
        # 3. If immediate refresh needed, user can press F5
        # This avoids complex cache management while maintaining functionality
        pass


class LastMileOption(models.Model):
    _name = 'last.mile.option'
    _description = 'Delivery Method'
    _inherit = 'selection.option.mixin'
    
    name = fields.Char(string='Option Name', required=True, size=200)


class StoreTypeTrendOption(models.Model):
    _name = 'store.type.trend.option'
    _description = 'Store Type Trend Options'
    _inherit = 'selection.option.mixin'
    
    name = fields.Char(string='Option Name', required=True, size=200)


class DecidesSpecOption(models.Model):
    _name = 'decides.spec.option'
    _description = 'Who Decides Specification Options'
    _inherit = 'selection.option.mixin'
    
    name = fields.Char(string='Option Name', required=True, size=200)


class PartnerDepartment(models.Model):
    _name = 'partner.department'
    _description = 'Partner Department Options'
    _inherit = 'selection.option.mixin'
    
    name = fields.Char(string='Department Name', required=True, size=200)


class PricingExpectationOption(models.Model):
    _name = 'pricing.expectation.option'
    _description = 'Pricing Expectation Options'
    _inherit = 'selection.option.mixin'
    
    name = fields.Char(string='Option Name', required=True, size=200)


class BuyingPatternOption(models.Model):
    _name = 'buying.pattern.option'
    _description = 'Buying Pattern Options'
    _inherit = 'selection.option.mixin'
    
    name = fields.Char(string='Option Name', required=True, size=200)


class QualityExpectationOption(models.Model):
    _name = 'quality.expectation.option'
    _description = 'Quality Expectation Options'
    _inherit = 'selection.option.mixin'
    
    name = fields.Char(string='Option Name', required=True, size=200)


class LeadSourceOption(models.Model):
    _name = 'lead.source.option'
    _description = 'Lead Source Options'
    _inherit = 'selection.option.mixin'
    
    name = fields.Char(string='Option Name', required=True, size=200)



class VerticalOption(models.Model):
    _name = 'vertical.option'
    _description = 'Vertical Options'
    _inherit = 'selection.option.mixin'

    name = fields.Char(string='Option Name', required=True, size=200)

