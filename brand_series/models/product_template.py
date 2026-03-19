# -*- coding: utf-8 -*-
from odoo import api, fields, models


class ProductTemplate(models.Model):
    _inherit = 'product.template'

    brand_id = fields.Many2one(
        'product.brand',
        string='品牌',
        help='产品所属的品牌'
    )
    
    series_id = fields.Many2one(
        'product.series',
        string='系列',
        help='产品所属的系列',
        domain="[('brand_id', '=', brand_id)]"
    )
    
    brand_code = fields.Char(
        string='品牌编号',
        related='brand_id.code',
        store=True,
        readonly=True
    )
    
    series_code = fields.Char(
        string='系列编号',
        related='series_id.code',
        store=True,
        readonly=True
    )
    
    @api.onchange('brand_id')
    def _onchange_brand_id(self):
        """当品牌改变时，清空系列"""
        if self.brand_id != self.series_id.brand_id:
            self.series_id = False