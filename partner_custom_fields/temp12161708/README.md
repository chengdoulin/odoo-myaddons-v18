# Partner Custom Fields Module

## Overview
The Partner Custom Fields module extends Odoo's partner (contact) management with additional business information and competitor tracking fields. This module helps sales teams better understand their customers' needs, preferences, and competitive landscape.

## Features
- **Business Information Tab**: Add fields for tracking customer pain points, pricing expectations, delivery requirements, buying patterns, and more.
- **Competitor Information Tab**: Track competitor details and store visit dates.
- **Selection Options Management**: Define custom options for several dropdown fields through dedicated configuration menus.
- **User-Friendly Interface**: All fields are organized in intuitive tabs for easy access and data entry.

## Installation
1. Copy the `partner_custom_fields` folder to your Odoo addons directory
2. Restart Odoo server
3. Go to Apps menu, search for "Partner Custom Fields" (make sure "Apps" filter is removed to see the module)
4. Click "Install" to activate the module

## Configuration
After installing the module, you need to configure the dropdown options for the following fields:

1. **Last Mile Delivery Options**
2. **Store Type Trend Options**
3. **Specification Decision Maker Options**

### To configure these options:
1. Go to **Contacts** > **Configuration** > **Others**
2. Select the option type you want to configure
3. Click "Create" to add new options
4. Each option requires a name and can have an optional description

## Usage
Once installed and configured, the custom fields will be available when viewing or editing any contact (partner):

1. Open any contact form
2. Navigate to the "Business Information" tab to view and edit business-related fields
3. Navigate to the "Competitor Information" tab to view and edit competitor details
4. Use the dropdown menus for fields like Last Mile Delivery, Store Type Trend, and Specification Decision Maker to select from your configured options

## Field Descriptions

### Business Information Tab
- **Customer Pain Points**: Key challenges or problems the customer faces
- **Pricing Expectation**: The customer's expected price range or budget constraints
- **Lead Time Expectation**: The customer's expected delivery timeframe
- **Quality Expectation**: The customer's quality requirements or standards
- **Buying Pattern**: How the customer typically makes purchases (e.g., bulk orders, recurring orders)
- **Buying Preference**: The customer's preferred purchasing methods or conditions
- **Last Mile Delivery**: Preferred final delivery method (dropdown from configured options)
- **Store Type Trend**: Type of store or business model trend (dropdown from configured options)
- **Specification Decision Maker**: Person or role responsible for making specification decisions (dropdown from configured options)

### Contact Form Fields
- **Department**: The department where the contact works
- **Secondary Email (电子邮件2)**: Alternative email address for the contact

## 变更日志

### 版本 18.0.1.2.0
- 新增字段：Existing Brand / Client Serving（现有品牌/服务客户），放置在Department字段后面
- 优化Email2字段位置：在Partner表单中，Email2现在显示在Email和Website之间，单独占一行
- 新增CRM集成：在CRM Lead表单的附加信息中显示Partner的Email2、Department和Existing Brand字段
- 修复视图继承问题：解决了简化表单和子联系人表单中website字段不存在导致的错误

### 版本 18.0.1.1.2
- 将最后一公里改为配送方案，但保留了最后一公里的SQL字段，以保持与旧版本的兼容性



### 版本 18.0.1.1.1
- 修复电子邮件2字段不显示的问题，移除了导致冲突的XML替换操作

### 版本 18.0.1.1.0
- 将电子邮件2字段从与电子邮件同一行移动到部门字段后面，避免显示问题

### 版本 18.0.1.0.9
- 参考kian_partner_stage模块实现方式，成功修复树视图继承定义，在联系人列表视图中添加部门和电子邮件2字段

### 版本 18.0.1.0.8
- 移除导致XML解析错误的树视图继承定义，修复模块升级问题

### 版本 18.0.1.0.7
- 修复树视图XML解析错误，使用正确的字段引用方式替代XPath表达式

### 版本 18.0.1.0.6
- 在联系人列表视图中添加部门和电子邮件2字段显示

### 版本 18.0.1.0.5
- 在联系人主窗体上添加部门和电子邮件字段显示

### 版本 18.0.1.0.4
- 添加子级联系人表单中的部门和电子邮件2字段
- 创建部门模型以支持部门关联
- 优化视图继承以确保字段在所有联系人表单中正确显示

### 版本 18.0.1.3.0
-- 新增了 13 个字段用于机会管理、潜在客户管理、客户分析等 ✅ 
-- 新增了 Opportunity Management 标签页，分为机会管理和潜在客户管理两个组 ✅
--  重组了 Business Information 标签页，分为5个专业组别 ✅ 
-- 修改了字段标签：Year Established 和 Alternate Email ✅ 
-- 移除了所有字段的翻译支持，便于 BI 报表数据调取
-- 以上内容于2025-12-09晚更新

### Competitor Information Tab
- **Competitor Name**: Names of competitors the customer works with
- **Competitor Background**: Background information about competitors
- **Store Visit Date**: Date when you or your team visited the customer's store

## Data Management
The module comes with demo data that provides example options for the dropdown fields. You can edit or remove these examples and add your own options as needed.

## Dependencies
This module depends on the following Odoo modules:
- base (standard Odoo module)
- contacts (standard Odoo module)

## Compatibility
This module is compatible with Odoo 18.0.

## Support
For any questions or issues with this module, please contact your system administrator or Odoo implementation partner.