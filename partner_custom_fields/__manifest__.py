# -*- coding: utf-8 -*-
{
    'name': 'Partner Custom Fields',
    'version':  '18.0.2.1.2',
    'category': 'Customer Relationship Management',
    'summary': 'Adds custom fields to partner form for business and competitor information',
    'description': '''
    This module adds multiple tabs to the partner form view:
    1. Opportunity Management - Contains opportunity and lead management fields
    2. Business Information - Contains customer profiling, decision mapping, pricing, risk, and delivery management
    3. Competitor Information - Contains competitor information fields
    ''',
    'changelog': '''
    18.0.2.1.2:
    - 新增字段:
      * 添加了一个Vertical的一对多字段
      * 添加目的洪字段
      * 添加 Social Media Link (社交媒体链接) 字段
      * 字段类型: Text (多行文本)
      * 位置: 放在 Department 字段之后
      * 仅对个人类型联系人 (company_type != 'company') 显示
      * 用于存储联系人的社交媒体资料链接
      * 应用于子级联系人表单
    
    18.0.2.0.0:
    - 新增字段:
      * 添加 Registered Address (注册地址) 字段
      * 字段类型: Text (多行文本)
      * 位置: 放在 Business Registration No 字段之前
      * 仅对公司类型 (company_type = 'company') 显示
      * 用于存储公司的官方注册地址信息
    
    18.0.1.12.4:
    - 字段类型修改:
      * 将 lead_time_exp (Lead Time Expectation) 字段从 Date 类型改为 Char 字符类型
      * 移除视图中的 date widget，改为普通文本输入框
      * 适合存储更灵活的交期期望信息（如 "2-3 weeks", "1 month" 等文本描述）
      * 注意：升级前需要先执行 SQL 语句修改数据库字段类型
    
    18.0.1.12.3:
    - 前端显示文本更新:
      * Credit & Risk Monitoring 标签页中的 "Credit Documents" 字段显示名称改为 "Attachment(s)"
      * 帮助提示文本从 "Upload credit-related documents" 改为 "Upload Documents"
      * Opportunity Management 标签页中的 Lead Source 选项 "Introduce" 改为 "Referral"
      * "Introducer" 字段显示名称改为 "Referred By"
      * "Referred By" 字段帮助提示改为 "Name of the person who referred the lead"
      * 添加了数据迁移脚本自动更新现有的 "Introduce" 选项为 "Referral"
      * 保持向后兼容性，支持现有数据的平滑升级
    
    18.0.1.12.2:
    - 修改 Credit Assess Summary 字段类型:
      * 将 Credit Assess Summary 从 Selection 选择字段改为 Text 文本字段
      * 移除了预定义的选择选项 (Low Risk, Medium Risk, High Risk, Critical Risk)
      * 现在用户可以自由输入任何信用评估内容
      * 提供更大的灵活性来记录详细的信用评估信息
      * 适合生产环境使用，支持卸载重装升级方式
    
    18.0.1.12.1:
    - 紧急修复数据库字段缺失问题:
      * 修复了 leadsource_introducer 字段在数据库中缺失导致的启动错误
      * 修复了 leadsource_other_detail 和 leadsources 字段缺失问题
      * 修复了 opportunities_value 字段的 currency_field 引用错误（改为 Float 类型）
      * 创建了自动数据库字段修复脚本 (fix_leadsource_introducer_field.py)
      * 添加了系统状态验证脚本 (verify_system_working.py)
      * 确保所有关键字段在数据库中正确创建
      * 解决了 Odoo 重启后无法打开应用的问题
      * 系统现在可以正常启动和使用
    
    18.0.1.12.0:
    - 新增 Lead Source 动态字段功能:
      * 添加 leadsource_introducer 字段（介绍人）
      * 添加 leadsource_other_detail 字段（其他来源说明）
      * 当选择 "Introduce" 时自动显示介绍人输入框
      * 当选择 "Other" 时自动显示其他来源说明输入框
      * 使用 attrs 属性实现动态显示/隐藏和必填验证
      * 优化 Lead Source 选项获取逻辑，支持特殊键值
      * 提供默认选项添加脚本
    
    18.0.1.11.4:
    - 优化选择字段缓存策略:
      * 移除 @api.model 装饰器，减少方法级缓存
      * 使用 search_read 替代 search，提高性能并减少对象缓存
      * 采用轻量级缓存策略，适合管理员配置、用户使用的场景
      * 缓存刷新时间：浏览器会话级别（关闭标签页重开）或按F5手动刷新
      * 平衡了性能和实时性，避免复杂的缓存管理
    
    18.0.1.11.3:
    - 临时禁用缓存清理功能:
      * 完全移除缓存清理逻辑以避免兼容性问题
      * 保留 Mixin 结构但 _clear_selection_cache 方法为空
      * 确保选择选项创建不会出错
      * 虽然新选项可能需要刷新页面才能看到，但至少不会报错
      * 后续版本将实现更好的缓存解决方案
    
    18.0.1.11.2:
    - 修复缓存清理方法错误:
      * 修复了 invalidate_cache() 方法在 Odoo 18 中的兼容性问题
      * 创建了 SelectionOptionMixin 抽象模型来统一管理缓存清理
      * 简化了所有选择选项模型的代码结构
      * 使用更安全的缓存清理机制，避免 AttributeError
      * 解决了创建选项时的 RPC_ERROR 问题
    
    18.0.1.11.1:
    - 解决选择字段缓存问题:
      * 为所有选择选项获取方法添加 @api.model 装饰器
      * 在选择选项模型中添加自动缓存清理机制
      * 当创建、更新或删除选项时自动清理相关缓存
      * 选择字段的 ID 值改为字符串类型以提高兼容性
      * 新选项现在会立即在选择字段中生效，无需手动刷新
      * 解决了需要按 Ctrl+F5 才能看到新选项的问题
    
    18.0.1.11.0:
    - 简化选择选项模型:
      * 移除所有选择选项模型的 description 字段
      * 移除多语言支持 (translate=True)
      * 将 name 字段改为普通 Char 类型，限制200字符
      * 简化视图，只显示 name 字段
      * 解决缓存问题，数据更新更及时
      * 影响模型：LastMileOption, StoreTypeTrendOption, DecidesSpecOption, PartnerDepartment, PricingExpectationOption, BuyingPatternOption, QualityExpectationOption, LeadSourceOption
      * 注意：需要卸载重装模块以完全移除旧字段
    
    18.0.1.10.1:
    - 移除配置菜单权限限制:
      * 移除了所有配置菜单的 groups 属性限制
      * 现在所有能进入联系人配置界面的用户都可以看到选项配置菜单
      * 包括：Buying Pattern, Quality Expectation, Pricing Expectation, Delivery Method, Store Type Trend Options, Specification Decision Maker, Lead Source
      * 简化了权限管理，提高了可用性
    
    18.0.1.10.0:
    - 重构 Lead Source 字段:
      * 删除了旧的 "Leads and Lead Sources" 文本字段 (leads_sources)
      * 新增了 "Lead Source" 选择字段 (leadsources)，支持可配置的选择选项
      * 在联系人配置菜单中添加了 "Lead Source" 配置选项
      * 管理员可以在 联系人 > 配置 > Others > Lead Source 中自定义选择选项
      * 提供了完整的视图和访问权限配置
      * 注意：此版本需要卸载重装模块以完全移除旧字段
    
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
    'depends': ['base', 'crm', 'brand_series'],
    'data': [
        'security/partner_custom_groups.xml',
        'security/ir.model.access.csv',
        'data/default_groups.xml',
        'data/lead_source_data.xml',
        'views/partner_views.xml',
        'views/selection_options_views.xml',
        'views/crm_lead_views.xml',
    ],
    # 'demo': [
    #     'demo/example_data.py',
    # ],
    'installable': True,
    'application': False,
    'auto_install': False,
    'license': 'LGPL-3',
}