# -*- coding: utf-8 -*-
from odoo import api, fields, models, _


class ProductBrand(models.Model):
    _name = 'product.brand'
    _description = 'Product Brand'
    _order = 'code, name'

    name = fields.Char(string='品牌名称', required=True, translate=True)
    code = fields.Char(string='品牌编号', required=True, copy=False)
    description = fields.Text(string='描述', translate=True)
    active = fields.Boolean(string='激活', default=True, help='取消勾选将存档该品牌，存档的品牌不会显示在下拉选择中')
    brand_image = fields.Binary(string='品牌图片', help='品牌logo或图片')
    
    # 系列相关字段
    series_ids = fields.One2many('product.series', 'brand_id', string='系列')
    series_count = fields.Integer(string='系列数量', compute='_compute_series_count', store=True)
    
    # 产品相关字段
    product_ids = fields.One2many('product.template', 'brand_id', string='产品')
    product_count = fields.Integer(string='产品数量', compute='_compute_product_count', store=True)

    _sql_constraints = [
        ('code_uniq', 'unique(code)', '品牌编号必须唯一！'),
        ('name_uniq', 'unique(name)', '品牌名称必须唯一！'),
    ]

    @api.depends('series_ids', 'series_ids.active')
    def _compute_series_count(self):
        # 只统计未存档（激活状态）的系列数量
        for brand in self:
            brand.series_count = self.env['product.series'].with_context(active_test=True).search_count([
                ('brand_id', '=', brand.id),
                ('active', '=', True)
            ])

    @api.depends('product_ids')
    def _compute_product_count(self):
        """计算品牌下的产品数量"""
        for brand in self:
            brand.product_count = len(brand.product_ids)

    def action_view_series(self):
        """查看品牌的系列"""
        self.ensure_one()
        return {
            'name': _('系列'),
            'type': 'ir.actions.act_window',
            'res_model': 'product.series',
            'view_mode': 'list,form',
            'domain': [('brand_id', '=', self.id)],
            'context': {
                'default_brand_id': self.id,
            },
        }

    def action_view_products(self):
        """查看品牌的产品"""
        self.ensure_one()
        return {
            'name': _('产品'),
            'type': 'ir.actions.act_window',
            'res_model': 'product.template',
            'view_mode': 'list,form,kanban',
            'domain': [('brand_id', '=', self.id)],
            'context': {
                'default_brand_id': self.id,
            },
        }