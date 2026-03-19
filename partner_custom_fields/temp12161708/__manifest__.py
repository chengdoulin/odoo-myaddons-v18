# -*- coding: utf-8 -*-
{
    'name': 'Partner Custom Fields',
    'version': '18.0.1.9.6',
    'category': 'Customer Relationship Management',
    'summary': 'Adds custom fields to partner form for business and competitor information',
    'description': '''
    This module adds multiple tabs to the partner form view:
    1. Opportunity Management - Contains opportunity and lead management fields
    2. Business Information - Contains customer profiling, decision mapping, pricing, risk, and delivery management
    3. Competitor Information - Contains competitor information fields
    ''',
    'changelog': '''
    18.0.1.9.6:
    - 修复升级错误，清理旧的 leads_sources 字段引用:
      * 删除数据库中对旧 leads_sources 字段的视图引用
      * 删除旧的 leads_sources 数据库列
      * 确保新的 lead_source, lead_referrer_name, lead_other_source_detail 字段正确创建
      * 清理孤立的数据引用
      * 解决升级时的字段不存在错误
    
    18.0.1.9.5:
    - 重新设计 Lead Sources 功能，简化实现:
      * 创建独立的 Lead Source 选项模型 (lead.source.option)
      * 添加可配置的 Lead Source 选项管理界面 (联系人 > 配置 > Others > Lead Sources)
      * 默认创建 "Introduce" 和 "Other" 两个选项
      * 当选择 "Introduce" 时显示 "This customer introduction" 字段
      * 当选择 "Other" 时显示 "Other source detail" 字段
      * 字段动态显示/隐藏，提供更好的用户体验
      * 完全独立于 UTM 系统，避免与其他模块冲突
      * 支持多语言和自定义排序
    
    18.0.1.9.4:
    - 紧急修复：移除动态字段功能，恢复系统稳定性:
      * 移除 referrer_name 和 other_source_detail 字段
      * 简化 Lead Sources 功能，仅保留基本的 UTM 来源选择
      * 解决字段不存在导致的系统无法启动问题
      * 为后续重新设计动态字段功能做准备
      * 建议使用卸载重装方式部署到其他环境
    
    18.0.1.9.3:
    - 增强 Lead Sources 字段功能，添加动态输入字段:
      * 当选择"介绍"来源时，自动显示"介绍人"输入字段（必填）
      * 当选择"其他"来源时，自动显示"其他来源详情"输入字段（必填）
      * 字段动态显示/隐藏，只有选择对应来源时才显示相关输入框
      * 自动创建"介绍"和"其他" UTM 来源选项
      * 添加字段值自动清理功能，切换来源时清空不相关字段
      * 提供与销售订单一致的用户体验
    
    18.0.1.9.2:
    - 修复 Lead Sources 字段迁移错误:
      * 解决了字段类型转换时的数据库错误
      * 改进了迁移脚本的错误处理机制
      * 提供了数据修复和清理工具
      * 确保 UTM 来源数据的完整性
      * 创建了故障排除和修复脚本
    
    18.0.1.9.1:
    - 优化 Opportunity Management 标签页的 Lead Sources 字段:
      * 显示名称从 "Leads and Lead Sources" 改为 "Lead Sources"
      * 字段类型从 Text 改为 Many2one，关联到 UTM 来源 (utm.source)
      * 用户现在可以从跟踪链 APP 的 UTMs > 来源 中选择预定义的来源选项
      * 提供更标准化和一致的线索来源管理
      * 支持与 Odoo 原生 UTM 系统的完整集成
    
    18.0.1.9.0:
    - 成功实现 Credit & Risk Monitoring 权限控制系统:
      * 解决了权限组无法在用户界面显示的问题
      * Credit & Risk Monitoring 标签页现在需要 "Credit & Risk Monitoring Access" 权限才能访问
      * 其他 3 个标签页 (Opportunity Management, Business Information, Competitor Information) 保持对所有用户开放
      * 配置菜单限制为 "Partner Custom Fields Manager" 组用户访问
      * 权限组正确显示在 设置 > 用户和公司 > 用户 > 权限 > Partner Custom Fields 分类下
      * 提供了完整的权限测试和验证工具
      * 创建了自动化升级和测试脚本
      * 权限控制系统运行稳定，满足企业级安全要求
    
    18.0.1.8.1:
    - Implemented targeted access control for Credit & Risk Monitoring only:
      * Credit & Risk Monitoring tab now requires "Credit & Risk Monitoring Access" permission
      * Other 3 tabs (Opportunity Management, Business Information, Competitor Information) remain open to all users
      * Configuration menus restricted to "Partner Custom Fields Manager" group
      * Simplified permission structure with only 2 groups: Credit Access and Manager
      * Perfect balance between security and usability
    
    18.0.1.8.0:
    - Removed all access control restrictions for maximum simplicity:
      * All 4 custom tabs (Opportunity Management, Business Information, Competitor Information, Credit & Risk Monitoring) are now accessible to all users
      * All configuration menus are accessible to all users with appropriate base permissions
      * Completely eliminated permission management complexity
      * All security group definitions are commented out but preserved for future use if needed
    
    18.0.1.7.1:
    - Simplified access control system:
      * Removed permissions for Opportunity Management, Business Information, and Competitor Information tabs (commented out for future use)
      * Kept only Credit & Risk Monitoring access control for sensitive financial information
      * Reduced complexity while maintaining security for critical data
      * Other permission groups can be easily re-enabled by uncommenting in security/partner_custom_groups.xml
    
    18.0.1.7.0:
    - Added comprehensive access control system:
      * Created 4 specific access groups for each tab: Opportunity Management, Business Information, Competitor Information, Credit & Risk Monitoring
      * Added Partner Custom Fields Manager group with full access to all tabs and configuration
      * Applied groups attribute to all custom tabs in partner form view
      * Restricted configuration menus to managers only
      * Created new security category "Partner Custom Fields" for organized permission management
    - Enhanced security structure for enterprise-level access control
    
    18.0.1.6.0:
    - Redesigned Business Information tab:
      * Removed 5 fields: Customer Behavior, Buying Preference, Pricing History, Decision-maker Mapping, Payment Status & Aging
      * Changed "Buying Pattern" from Char to Selection field with configurable options
      * Changed "Quality Expectation" from Char to Selection field with configurable options
      * Removed Credit & Risk Monitoring group from Business Information tab
    - Added new Credit & Risk Monitoring tab:
      * Renamed "Risk Level" to "Credit Assess Summary"
      * Added "Credit Documents" field for document upload (Many2many to ir.attachment)
    - Added new configuration models and menus:
      * Buying Pattern options under Contacts > Configuration > Others
      * Quality Expectation options under Contacts > Configuration > Others
    - All removed fields kept as legacy fields for backward compatibility
    
    18.0.1.5.0:
    - Redesigned Opportunity Management tab:
      * Changed "Opportunities (Products)" display label to "Opportunities" with help text "Always write the latest content at the top of the feed/list"
      * Removed fields: Opportunities Value, Closing Stage, Quotation Details & History, Potential Growth Opportunities
      * Updated "Sales Pipeline Forecast" help text to "Always write the latest content at the top of the feed/list"
      * Changed "Pricing Expectation" from Char to Selection field with configurable options
      * Changed "Customer Pain Point" field type from Char to Text
      * Removed grouping - all fields now display without groups in single layout
      * Added new Pricing Expectation configuration model and menu under Contacts > Configuration > Others
    
    18.0.1.4.0:
    - Enhanced Competitor Information tab with three competitor groups:
      * Renamed original fields: competitor_name → competitor_name1, competitor_backgroud → competitor_background1, store_visit_date → competitor_store_visit1
      * Changed field types: competitor_background1 from Char to Text, competitor_store_visit1 from Date to Text
      * Added Competitor2 group: competitor_name2, competitor_background2, competitor_store_visit2
      * Added Competitor3 group: competitor_name3, competitor_background3, competitor_store_visit3
      * Organized display into three groups (Competitor1, Competitor2, Competitor3) with consistent field labels
      * Kept legacy fields for backward compatibility during migration
    
    18.0.1.3.0:
    - Added new Opportunity Management tab with two groups:
      * Opportunity Management: opportunities (products, value, closing stage), quotation details & history, sales pipeline forecast, lead time expectation, pricing expectation
      * Lead Management: leads and lead sources, customer pain point, potential growth opportunities
    - Reorganized Business Information tab into five groups:
      * Customer Profiling & Behavior Analysis: customer behavior, buying pattern, buying preference, store type trend, specification decision maker
      * Account & Decision Mapping: decision-maker mapping, approval process within the company
      * Pricing & Terms Management: pricing history, discounts or negotiations
      * Credit & Risk Monitoring: payment status & aging, risk level
      * Delivery & Service Management: delivery method, quality expectation, in-house facilities
    - Changed field labels: "Open For Business" → "Year Established", "Email2" → "Alternate Email"
    - Added 11 new fields: opportunities_products, opportunities_value, opportunities_closing_stage, quotation_details_history, sales_pipeline_forecast, leads_sources, potential_growth, customer_behavior, decision_maker_mapping, pricing_history, discounts_negotiations, payment_status_aging, risk_level
    - Removed translate=True from all fields for better BI reporting compatibility (no translation support)
    
    18.0.1.2.8:
    - Changed layout: moved company-specific fields after VAT field for better visual alignment
    - Removed separate Company Information group
    - Fields now appear in sequence: Business Registration No, Open For Business, Years in Operation, Market listed quote
    
    18.0.1.2.7:
    - Removed 2 company-specific fields: Registered Address, Business Address
    - Updated view layout to remove references to deleted fields
    
    18.0.1.2.6:
    - Changed company-specific fields from translatable to regular Char fields for better BI reporting compatibility
    
    18.0.1.2.5:
    - Modified Department field visibility: now only shows for individual contacts, not for companies
    
    18.0.1.2.4:
    - Removed 4 company-specific fields: Trading Name, VAT/GST No, Nature of Business, Estimated Monthly Purchases
    - Updated view layout to remove references to deleted fields
    
    18.0.1.2.3:
    - Added 8 new company-specific fields: Trading Name, Business Registration No, VAT/GST No, Registered Address, Business Address, Market listed quote, Nature of Business, Estimated Monthly Purchases
    - Added year selection field for company opening year
    - Added automatic calculation of years in operation based on current year minus opening year
    - Updated company name placeholder from "e.g. Lumber Inc" to "Legal Business Name"
    - Added help text for all new fields
    ''',
    'author': 'sander lin',
    'website': 'https://www.kian.com.cn',
    'depends': ['base', 'crm'],
    'data': [
        'security/partner_custom_groups.xml',
        'security/ir.model.access.csv',
        'data/default_groups.xml',
        'data/utm_source_data.xml',
        'data/lead_source_data.xml',
        'views/partner_views.xml',
        'views/selection_options_views.xml',
        'views/crm_lead_views.xml',
        'views/lead_source_views.xml',
    ],
    # 'demo': [
    #     'demo/example_data.py',
    # ],
    'installable': True,
    'application': False,
    'auto_install': False,
    'license': 'LGPL-3',
}