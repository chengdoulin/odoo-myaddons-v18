# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import UserError


class ResPartner(models.Model):
    _inherit = "res.partner"

    def action_export_excel_template(self):
        """
        导出Excel模板供业务员填写
        """
        self.ensure_one()
        
        wizard = self.env['partner.excel.import'].create({'export_mode': True})
        return {
            'name': _('Export Excel Template'),
            'type': 'ir.actions.act_window',
            'res_model': 'partner.excel.import',
            'res_id': wizard.id,
            'view_mode': 'form',
            'view_id': self.env.ref('partner_excel_import.partner_excel_import_view_form', raise_if_not_found=False).id,
            'target': 'new',
        }

    def action_import_excel(self):
        """
        打开Excel导入向导
        """
        self.ensure_one()
        
        wizard = self.env['partner.excel.import'].create({'export_mode': False})
        return {
            'name': _('Import Partners from Excel'),
            'type': 'ir.actions.act_window',
            'res_model': 'partner.excel.import',
            'res_id': wizard.id,
            'view_mode': 'form',
            'view_id': self.env.ref('partner_excel_import.partner_excel_import_view_form', raise_if_not_found=False).id,
            'target': 'new',
        }
