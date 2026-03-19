# -*- coding: utf-8 -*-

import base64
import io
import xlsxwriter
from odoo import models, fields, api, _
from odoo.exceptions import UserError, ValidationError


class PartnerExcelImport(models.TransientModel):
    _name = 'partner.excel.import'
    _description = 'Partner Excel Import/Export Wizard'

    excel_file = fields.Binary(
        string='Excel File',
        help='Upload the Excel file with partner data'
    )
    file_name = fields.Char(
        string='File Name'
    )
    export_mode = fields.Boolean(
        string='Export Mode',
        default=False,
        help='If True, this wizard is used for exporting template'
    )
    import_result = fields.Text(
        string='Import Result',
        readonly=True
    )

    def action_export_template(self):
        """
        导出Excel模板供业务员填写
        Excel模板包含两个工作表：
        1. 公司客户信息
        2. 子级联系人信息
        """
        output = io.BytesIO()
        workbook = xlsxwriter.Workbook(output, {'in_memory': True})

        # 创建公司客户信息工作表
        company_sheet = workbook.add_worksheet('公司客户信息')
        
        # 定义列标题和宽度
        company_headers = [
            '公司名称*', '客户代码', '邮箱', '电话', '国家', '省/州', '城市', 
            '街道', '邮编', '网站', '备注', '是否客户(Y/N)', '是否供应商(Y/N)'
        ]
        company_widths = [30, 15, 25, 15, 15, 15, 15, 30, 10, 25, 30, 10, 10]
        
        # 设置标题格式
        header_format = workbook.add_format({
            'bold': True,
            'bg_color': '#4F81BD',
            'font_color': 'white',
            'border': 1,
            'align': 'center',
            'valign': 'vcenter'
        })
        
        # 写入公司客户表头
        for col, (header, width) in enumerate(zip(company_headers, company_widths)):
            company_sheet.write(0, col, header, header_format)
            company_sheet.set_column(col, col, width)
        
        # 添加示例数据
        company_sheet.write(1, 0, '示例科技有限公司')
        company_sheet.write(1, 1, 'COMP001')
        company_sheet.write(1, 2, 'info@example.com')
        company_sheet.write(1, 3, '021-12345678')
        company_sheet.write(1, 4, '中国')
        company_sheet.write(1, 5, '上海市')
        company_sheet.write(1, 6, '上海市')
        company_sheet.write(1, 7, '浦东新区张江高科技园区')
        company_sheet.write(1, 8, '201203')
        company_sheet.write(1, 9, 'www.example.com')
        company_sheet.write(1, 10, '这是示例备注')
        company_sheet.write(1, 11, 'Y')
        company_sheet.write(1, 12, 'N')

        # 创建子级联系人信息工作表
        contact_sheet = workbook.add_worksheet('子级联系人信息')
        
        # 定义列标题和宽度
        contact_headers = [
            '公司名称*', '联系人姓名*', '职位', '邮箱', '手机', '工作电话', 
            '备注', '是否主要联系人(Y/N)'
        ]
        contact_widths = [30, 20, 15, 25, 15, 15, 30, 15]
        
        # 写入子级联系人表头
        for col, (header, width) in enumerate(zip(contact_headers, contact_widths)):
            contact_sheet.write(0, col, header, header_format)
            contact_sheet.set_column(col, col, width)
        
        # 添加示例数据
        contact_sheet.write(1, 0, '示例科技有限公司')
        contact_sheet.write(1, 1, '张三')
        contact_sheet.write(1, 2, '销售经理')
        contact_sheet.write(1, 3, 'zhangsan@example.com')
        contact_sheet.write(1, 4, '13800138000')
        contact_sheet.write(1, 5, '021-87654321')
        contact_sheet.write(1, 6, '主要联系人')
        contact_sheet.write(1, 7, 'Y')
        
        contact_sheet.write(2, 0, '示例科技有限公司')
        contact_sheet.write(2, 1, '李四')
        contact_sheet.write(2, 2, '财务总监')
        contact_sheet.write(2, 3, 'lisi@example.com')
        contact_sheet.write(2, 4, '13900139000')
        contact_sheet.write(2, 5, '021-87654322')
        contact_sheet.write(2, 6, '财务联系人')
        contact_sheet.write(2, 7, 'N')

        # 添加说明工作表
        info_sheet = workbook.add_worksheet('填写说明')
        
        info_format = workbook.add_format({
            'text_wrap': True,
            'valign': 'top',
            'align': 'left'
        })
        
        info_sheet.set_column('A:A', 80)
        
        instructions = [
            ['填写说明：', ''],
            ['', ''],
            ['1. 公司客户信息表：', ''],
            ['   - 公司名称*：必填，公司类型的客户名称'],
            ['   - 客户代码：可选，公司的唯一标识代码'],
            ['   - 邮箱：公司的邮箱地址'],
            ['   - 电话：公司的联系电话'],
            ['   - 国家：公司所在国家'],
            ['   - 省/州：公司所在的省或州'],
            ['   - 城市：公司所在的城市'],
            ['   - 街道：公司详细地址'],
            ['   - 邮编：邮政编码'],
            ['   - 网站：公司网站'],
            ['   - 备注：其他备注信息'],
            ['   - 是否客户(Y/N)：Y表示是客户，N表示不是'],
            ['   - 是否供应商(Y/N)：Y表示是供应商，N表示不是'],
            ['', ''],
            ['2. 子级联系人信息表：', ''],
            ['   - 公司名称*：必填，必须与公司客户信息表中的公司名称一致'],
            ['   - 联系人姓名*：必填，子级联系人的姓名'],
            ['   - 职位：联系人的职位'],
            ['   - 邮箱：联系人的邮箱'],
            ['   - 手机：联系人的手机号码'],
            ['   - 工作电话：联系人的工作电话'],
            ['   - 备注：联系人备注信息'],
            ['   - 是否主要联系人(Y/N)：Y表示是主要联系人，N表示不是'],
            ['', ''],
            ['重要提示：', ''],
            ['   - 带*号的字段为必填项'],
            ['   - 每个公司客户必须至少有一个子级联系人'],
            ['   - 公司名称在两个表中必须完全一致（包括空格）'],
            ['   - 如果一家公司有多个联系人，请在子级联系人表中添加多行'],
            ['   - 是否客户/供应商字段只填写Y或N，不区分大小写'],
        ]
        
        for row, instruction in enumerate(instructions):
            info_sheet.write(row, 0, instruction[0], info_format)

        workbook.close()
        
        # 准备下载
        output.seek(0)
        excel_data = base64.b64encode(output.read())
        
        attachment = self.env['ir.attachment'].create({
            'name': '客户信息导入模板.xlsx',
            'datas': excel_data,
            'res_model': self._name,
            'res_id': self.id,
            'type': 'binary',
        })
        
        return {
            'type': 'ir.actions.act_url',
            'url': f'/web/content/{attachment.id}?download=true',
            'target': 'self',
        }

    def action_import_data(self):
        """
        导入Excel数据
        """
        if not self.excel_file:
            raise UserError(_('Please upload an Excel file first.'))
        
        try:
            import openpyxl
        except ImportError:
            raise UserError(_('Please install openpyxl library: pip install openpyxl'))
        
        # 读取Excel文件
        try:
            file_data = base64.b64decode(self.excel_file)
            workbook = openpyxl.load_workbook(io.BytesIO(file_data), data_only=True)
        except Exception as e:
            raise UserError(_('Failed to read Excel file: %s') % str(e))
        
        # 检查工作表
        if '公司客户信息' not in workbook.sheetnames or '子级联系人信息' not in workbook.sheetnames:
            raise UserError(_('Excel file must contain "公司客户信息" and "子级联系人信息" worksheets.'))
        
        company_sheet = workbook['公司客户信息']
        contact_sheet = workbook['子级联系人信息']
        
        # 读取公司客户数据
        companies_data = self._read_company_data(company_sheet)
        
        # 读取子级联系人数据
        contacts_data = self._read_contact_data(contact_sheet)
        
        # 验证数据
        self._validate_import_data(companies_data, contacts_data)
        
        # 导入数据
        result = self._import_partners(companies_data, contacts_data)
        
        self.import_result = result
        return {
            'type': 'ir.actions.act_window',
            'res_model': self._name,
            'res_id': self.id,
            'view_mode': 'form',
            'view_id': self.env.ref('partner_excel_import.partner_excel_import_view_form', raise_if_not_found=False).id,
            'target': 'new',
            'context': {'default_import_result': result},
        }

    def _read_company_data(self, sheet):
        """
        读取公司客户数据
        """
        companies = []
        headers = None
        
        for row_idx, row in enumerate(sheet.iter_rows(values_only=True), 1):
            if row_idx == 1:
                headers = row
                continue
            
            if not row[0]:  # 公司名称为空则跳过
                continue
            
            company = {
                'name': str(row[0]).strip() if row[0] else '',
                'ref': str(row[1]).strip() if row[1] else '',
                'email': str(row[2]).strip() if row[2] else '',
                'phone': str(row[3]).strip() if row[3] else '',
                'country_name': str(row[4]).strip() if row[4] else '',
                'state_name': str(row[5]).strip() if row[5] else '',
                'city': str(row[6]).strip() if row[6] else '',
                'street': str(row[7]).strip() if row[7] else '',
                'zip': str(row[8]).strip() if row[8] else '',
                'website': str(row[9]).strip() if row[9] else '',
                'comment': str(row[10]).strip() if row[10] else '',
                'is_customer': str(row[11]).strip().upper() == 'Y' if row[11] else True,
                'is_vendor': str(row[12]).strip().upper() == 'Y' if row[12] else False,
            }
            companies.append(company)
        
        return companies

    def _read_contact_data(self, sheet):
        """
        读取子级联系人数据
        """
        contacts = []
        
        for row_idx, row in enumerate(sheet.iter_rows(values_only=True), 1):
            if row_idx == 1:  # 跳过表头
                continue
            
            if not row[0]:  # 公司名称为空则跳过
                continue
            
            contact = {
                'company_name': str(row[0]).strip() if row[0] else '',
                'name': str(row[1]).strip() if row[1] else '',
                'function': str(row[2]).strip() if row[2] else '',
                'email': str(row[3]).strip() if row[3] else '',
                'mobile': str(row[4]).strip() if row[4] else '',
                'phone': str(row[5]).strip() if row[5] else '',
                'comment': str(row[6]).strip() if row[6] else '',
                'is_main_contact': str(row[7]).strip().upper() == 'Y' if row[7] else False,
            }
            contacts.append(contact)
        
        return contacts

    def _validate_import_data(self, companies_data, contacts_data):
        """
        验证导入数据
        """
        if not companies_data:
            raise UserError(_('No company data found in the Excel file.'))
        
        # 检查必填字段
        for company in companies_data:
            if not company['name']:
                raise UserError(_('Company name is required.'))
        
        for contact in contacts_data:
            if not contact['company_name']:
                raise UserError(_('Company name is required for contact.'))
            if not contact['name']:
                raise UserError(_('Contact name is required.'))
        
        # 检查每个客户类型的公司是否有至少一个联系人
        company_name_to_is_customer = {c['name']: c['is_customer'] for c in companies_data}
        contact_company_names = {c['company_name'] for c in contacts_data}
        
        # 只检查客户类型的公司
        missing_contacts = []
        for company_name, is_customer in company_name_to_is_customer.items():
            if is_customer and company_name not in contact_company_names:
                missing_contacts.append(company_name)
        
        if missing_contacts:
            raise UserError(
                _('The following customer companies do not have any contacts: %s. '
                  'Each customer company must have at least one contact.') 
                % ', '.join(missing_contacts)
            )
        
        # 检查联系人的公司是否都存在
        company_names = {c['name'] for c in companies_data}
        invalid_contacts = contact_company_names - company_names
        if invalid_contacts:
            raise UserError(
                _('The following company names in contacts do not exist in company data: %s') 
                % ', '.join(invalid_contacts)
            )

    def _import_partners(self, companies_data, contacts_data):
        """
        导入客户和联系人数据
        """
        created_companies = []
        created_contacts = []
        errors = []
        
        # 使用skip_child_contact_check上下文跳过子联系人检查
        # 因为我们会批量创建，最后再验证
        import_context = {
            'skip_child_contact_check': True,
        }
        
        try:
            # 创建公司客户
            for company_data in companies_data:
                try:
                    # 查找国家
                    country_id = False
                    if company_data['country_name']:
                        country = self.env['res.country'].search(
                            [('name', '=', company_data['country_name'])], limit=1
                        )
                        if country:
                            country_id = country.id
                    
                    # 查找省/州
                    state_id = False
                    if company_data['state_name'] and country_id:
                        state = self.env['res.country.state'].search(
                            [('name', '=', company_data['state_name']), 
                             ('country_id', '=', country_id)], limit=1
                        )
                        if state:
                            state_id = state.id
                    
                    # 创建公司
                    company = self.env['res.partner'].with_context(**import_context).create({
                        'name': company_data['name'],
                        'ref': company_data['ref'],
                        'email': company_data['email'],
                        'phone': company_data['phone'],
                        'country_id': country_id,
                        'state_id': state_id,
                        'city': company_data['city'],
                        'street': company_data['street'],
                        'zip': company_data['zip'],
                        'website': company_data['website'],
                        'comment': company_data['comment'],
                        'is_company': True,
                        'is_customer': company_data['is_customer'],
                        'is_vendor': company_data['is_vendor'],
                    })
                    
                    created_companies.append({
                        'name': company.name,
                        'id': company.id,
                    })
                    
                except Exception as e:
                    errors.append(f"创建公司 '{company_data['name']}' 失败: {str(e)}")
            
            # 创建子级联系人
            company_map = {c['name']: c['id'] for c in created_companies}
            
            for contact_data in contacts_data:
                try:
                    company_id = company_map.get(contact_data['company_name'])
                    if not company_id:
                        errors.append(f"联系人 '{contact_data['name']}' 的公司 '{contact_data['company_name']}' 未找到")
                        continue
                    
                    # 创建联系人
                    contact = self.env['res.partner'].create({
                        'name': contact_data['name'],
                        'function': contact_data['function'],
                        'email': contact_data['email'],
                        'mobile': contact_data['mobile'],
                        'phone': contact_data['phone'],
                        'comment': contact_data['comment'],
                        'parent_id': company_id,
                        'type': 'contact',
                        'is_company': False,
                    })
                    
                    # 如果是主要联系人，更新公司的主要联系人
                    if contact_data['is_main_contact']:
                        company = self.env['res.partner'].browse(company_id)
                        company.write({
                            'child_ids': [(1, contact.id, {'type': 'contact'})],
                        })
                    
                    created_contacts.append({
                        'name': contact.name,
                        'company': contact_data['company_name'],
                        'id': contact.id,
                    })
                    
                except Exception as e:
                    errors.append(f"创建联系人 '{contact_data['name']}' 失败: {str(e)}")
            
            # 生成结果报告
            result_parts = []
            result_parts.append(f"导入完成！")
            result_parts.append(f"成功创建公司: {len(created_companies)} 家")
            result_parts.append(f"成功创建联系人: {len(created_contacts)} 个")
            
            if errors:
                result_parts.append(f"\n错误信息:")
                result_parts.extend(errors)
            
            return '\n'.join(result_parts)
            
        except Exception as e:
            raise UserError(_('Import failed: %s') % str(e))
