# -*- coding: utf-8 -*-

from odoo import api, fields, models, _


class ProductSeries(models.Model):
    _name = 'product.series'
    _description = 'Product Series'
    _order = 'brand_id, name'

    name = fields.Char(
        string='系列名称',
        required=True,
        translate=True,
        help='系列的名称'
    )
    
    code = fields.Char(
        string='系列编号',
        required=True,
        size=15,
        help='系列的唯一编号'
    )
    
    brand_id = fields.Many2one(
        'product.brand',
        string='品牌',
        required=True,
        ondelete='cascade',
        help='系列所属的品牌'
    )
    
    brand_code = fields.Char(
        string='品牌编号',
        related='brand_id.code',
        store=True,
        readonly=True,
        help='品牌的编号'
    )
    
    description = fields.Text(
        string='描述',
        translate=True,
        help='系列的详细描述'
    )
    
    active = fields.Boolean(
        string='激活',
        default=True,
        help='取消勾选将存档该系列，存档的系列不会显示在下拉选择中'
    )
    
    # 产品相关字段
    product_ids = fields.One2many('product.template', 'series_id', string='产品')
    product_count = fields.Integer(string='产品数量', compute='_compute_product_count', store=True)
    
    _sql_constraints = [
        ('code_uniq', 'unique(code)', '系列编号必须唯一！'),
        ('name_brand_uniq', 'unique(name, brand_id)', '同一品牌下的系列名称必须唯一！'),
    ]
    
    def copy(self, default=None):
        self.ensure_one()
        default = dict(default or {})
        if 'code' not in default:
            default['code'] = _("{} (copy)").format(self.code)
        return super(ProductSeries, self).copy(default)
    
    @api.depends('product_ids')
    def _compute_product_count(self):
        """计算系列下的产品数量"""
        for series in self:
            series.product_count = len(series.product_ids)
    
    def name_get(self):
        result = []
        for series in self:
            name = f"[{series.code}] {series.brand_id.name} - {series.name}"
            result.append((series.id, name))
        return result
    
    def action_view_products(self):
        """查看系列的产品"""
        self.ensure_one()
        return {
            'name': _('产品'),
            'type': 'ir.actions.act_window',
            'res_model': 'product.template',
            'view_mode': 'list,form,kanban',
            'domain': [('series_id', '=', self.id)],
            'context': {
                'default_series_id': self.id,
                'default_brand_id': self.brand_id.id,
            },
        }