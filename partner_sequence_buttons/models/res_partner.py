from odoo import models, fields, api


class ResPartner(models.Model):
    _inherit = 'res.partner'

    vendor_type = fields.Selection([
        ('company', '对公（公司）'),
        ('individual', '对私（个人）'),
    ], string='供应商类型', help='选择供应商类型以生成对应的编号格式')

    def action_generate_customer_code(self):
        """生成客户编号按钮"""
        # 检查是否为客户（如果字段存在）
        if hasattr(self, 'is_customer') and not self.is_customer:
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': '提示',
                    'message': '请先勾选"是客户"',
                    'type': 'warning',
                }
            }
        
        # 检查是否已有参考编号
        if self.ref:
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': '提示',
                    'message': f'参考字段已有值: {self.ref}。如需重新生成，请先清空参考字段。',
                    'type': 'warning',
                }
            }
        
        # 生成客户编号
        sequence_code = self.env['ir.sequence'].sudo().next_by_code("partner.customer.code")
        if sequence_code:
            # 自动填入参考字段
            self.write({'ref': sequence_code})
            
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': '成功',
                    'message': f'已生成客户编号: {sequence_code}',
                    'type': 'success',
                }
            }
        else:
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': '错误',
                    'message': '客户序列不存在，请联系管理员',
                    'type': 'danger',
                }
            }

    def action_generate_vendor_code(self):
        """生成供应商编号按钮"""
        # 检查是否为供应商（如果字段存在）
        if hasattr(self, 'is_vendor') and not self.is_vendor:
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': '提示',
                    'message': '请先勾选"是供应商"',
                    'type': 'warning',
                }
            }
        
        # 检查是否选择了供应商类型
        if not self.vendor_type:
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': '提示',
                    'message': '请先选择供应商类型（对公/对私）',
                    'type': 'warning',
                }
            }
        
        # 检查是否已有参考编号
        if self.ref:
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': '提示',
                    'message': f'参考字段已有值: {self.ref}。如需重新生成，请先清空参考字段。',
                    'type': 'warning',
                }
            }
        
        # 根据供应商类型生成不同的编号
        if self.vendor_type == 'company':
            # 对公供应商：S + 4位数字
            sequence_code = self.env['ir.sequence'].sudo().next_by_code("partner.vendor.company.code")
            vendor_type_name = '对公供应商'
        else:
            # 对私供应商：SP + 3位数字
            sequence_code = self.env['ir.sequence'].sudo().next_by_code("partner.vendor.individual.code")
            vendor_type_name = '对私供应商'
        
        if sequence_code:
            # 自动填入参考字段
            self.write({'ref': sequence_code})
            
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': '成功',
                    'message': f'已生成{vendor_type_name}编号: {sequence_code}',
                    'type': 'success',
                }
            }
        else:
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': '错误',
                    'message': f'{vendor_type_name}序列不存在，请联系管理员',
                    'type': 'danger',
                }
            }