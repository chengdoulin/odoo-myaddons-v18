# Changelog - Partner Stage

All notable changes to this project will be documented in this file.

## [18.0.1.6.8] - 2026-03-20

### Fixed
- **重要修复**: 修复卸载 `base_tier_validation` / `partner_tier_validation` / `partner_validation_required_fields` 三个模块后，客户表单中 `registered_address`、`business_registration_no`、`open_for_business`、`years_in_operation`、`market_listed_quote` 五个字段的字段名（label）不显示的问题

### Technical
- 重构 `get_view` 方法中对视图 arch 的修改方式
- 原实现使用 `lxml.etree.XML()` 解析 + `etree.tostring()` 重新序列化整个视图 arch，导致 Odoo 视图继承合并后字段的 label 渲染上下文被破坏
- 新实现改用 Python `re` 正则字符串替换，直接在匹配到的 `<field>` tag 上追加 `class` 和 `placeholder` 属性，不重新序列化 arch，完全保留原有视图结构
- 移除 `from lxml import etree` 依赖，改为 `import re`



### Changed
- **重要改进**: 优化公司联系人子联系人验证逻辑
- 修改 `_check_company_has_child_contacts` 方法，现在只对"是客户"（is_customer=True）的公司类型联系人进行子联系人验证
- 解决多公司功能冲突问题：Odoo系统公司（非客户）现在可以直接创建，无需子联系人
- 保持对客户公司的严格验证：客户类型的公司仍然必须至少有一个子联系人

### Fixed
- 修复多公司功能无法使用的问题
- 修复创建Odoo系统公司时被错误要求添加子联系人的Bug

### Technical
- 在 `_check_company_has_child_contacts` 方法中添加 `is_customer` 字段检查
- 更新方法文档字符串，明确说明只验证客户类型的公司

## [18.0.1.6.6] - 2025-12-14

### Fixed
- **重要修复**: Company Contact Only 功能权限控制问题
- 修复所有用户都只能创建公司类型联系人的Bug
- 修复管理员和普通用户看不到"个人"联系人选项的问题

### Changed
- 重构权限检查逻辑，只对明确设置为 "Company Contact Only" 的用户进行限制
- 优化UI显示控制，使用计算字段动态控制联系人类型字段可见性
- 为 Company Contact Only 用户豁免"公司必须有子联系人"的要求

### Added
- 新增计算字段 `user_has_company_only_permission` 用于权限检测
- 添加用户友好的提示信息，告知 Company Contact Only 用户的限制
- 完善子联系人创建逻辑，允许所有用户为公司创建个人类型的子联系人

### Technical
- 修改 `_check_contact_type_permission` 方法的默认值处理逻辑
- 重构 `res_partner_company_only_views.xml` 视图，使用条件显示
- 优化 `_check_company_has_child_contacts` 方法，添加权限豁免逻辑

## [18.0.1.1.0] - 2025-11-27

### Added
- 添加业务单据确认时的合作伙伴阶段验证功能
- 销售订单（Sale Order）：只有Active阶段的客户才能确认订单
- 采购订单（Purchase Order）：只有Active阶段的供应商才能确认订单
- 库存调拨（Stock Picking）：只有Active阶段的合作伙伴才能验证调拨
- 发票/账单（Invoice/Bill）：只有Active阶段的合作伙伴才能过账
- CRM商机（CRM Opportunity）：只有Active阶段的客户才能标记为赢单
- 新增模型文件：sale_order.py, purchase_order.py, stock_picking.py, account_move.py, crm_lead.py
- 添加中文功能说明文档：README_PARTNER_VALIDATION_CN.md

### Changed
- 更新模块依赖：添加 sale, purchase, stock, account, crm 模块
- Draft阶段的合作伙伴只能保存单据为草稿，不能确认

### Technical
- 所有验证逻辑在相应的确认方法中实现
- 使用UserError提供清晰的错误提示
- 替代原有的kian_partner_approve模块功能

## [18.0.1.0.9] - 2025-11-27

### Fixed
- 修复批量操作后state字段不同步导致颜色显示错误的问题
- 在action方法中同时更新stage_id和state字段
- 确保列表视图中的颜色徽章正确显示

## [18.0.1.0.8] - 2025-11-27

### Fixed
- 修复批量操作返回值错误（AttributeError: 'bool' object has no attribute 'setdefault'）
- 将action方法返回值从True改为{'type': 'ir.actions.act_window_close'}

## [18.0.1.0.7] - 2025-11-27

### Changed
- 移除表单中的"Set Active"和"Set Inactive"按钮
- 只保留批量操作功能，避免绕过审批流程

### Added
- 为批量操作添加权限限制（只在列表视图显示）
- 只有Partner Stage Manager组成员可以使用批量操作

## [18.0.1.0.6] - 2025-11-27

### Added
- 创建Partner Stage Manager权限组
- 实现stage_id字段的权限控制
- 在write方法中添加权限检查

### Changed
- 普通用户无法直接修改stage
- 只有Partner Stage Manager可以修改stage

## [18.0.1.0.5] - 2025-11-27

### Added
- 添加三个批量操作：Set Stage to Draft/Active/Inactive
- 添加表单中的快捷按钮
- 创建server actions数据文件

## [18.0.1.0.4] - 2025-11-27

### Changed
- 优化表单布局，statusbar显示更美观

## [18.0.1.0.3] - 2025-11-27

### Added
- 为res.partner.stage模型添加color字段
- 在stage配置界面添加颜色选择器
- 创建migration脚本设置默认颜色（Draft=蓝色，Active=绿色，Inactive=灰色）

### Changed
- 优化列表视图，使用badge widget和颜色装饰
- 优化看板视图，添加stage显示
- 在stage视图中添加sequence字段

## [18.0.1.0.2] - 2025-11-27

### Changed
- 修改默认stage从Active改为Draft
- 移除partner_stage_data.xml的noupdate属性
- 创建migration脚本强制更新默认stage设置

### Added
- 添加post-migration脚本（18.0.1.0.2/post-migration.py）
- 更新init_hook.py，确保Draft为默认stage

## [18.0.1.0.1] - 2025-11-26

### Changed
- 从Odoo 17.0升级到18.0
- 修复view_partner_simple_form继承问题（zip字段改为name字段）
- 更新视图XML语法以兼容Odoo 18.0

### Fixed
- 修复列表视图继承（使用xpath定位list元素）
- 简化看板视图继承

## [17.0.1.0.1]

### Added
- 初始版本
- 基础的联系人阶段管理功能
- Draft、Active、Inactive三个默认阶段
