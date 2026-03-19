# Changelog

All notable changes to this project will be documented in this file.

## [18.0.1.4.0] - 2026-03-13

### Added

#### 新增机率字段 (Probability)
- **新增必填字段 probability_level**：用于评估商机成功可能性
- **4个机率等级选项**：
  - < 25%：初步接触，客户兴趣不明确
  - < 50%：有意向，但存在较多障碍
  - < 75%：意向明确，正在商谈细节
  - < 100%：基本确定，等待最终确认
- **字段位置优化**：显示在销售员（user_id）字段后面
- **启用变更跟踪**：自动记录机率的变更历史
- **Kanban卡片显示**：在Pipeline渠道视图的卡片上显示机率信息

### Changed
- 优化了表单视图的字段布局
- 改进了Kanban卡片视图的信息展示

### Documentation
- 更新了 README.md 和 README_CN.md
- 添加了 UPDATE_v1.4.0.md 更新说明
- 更新了版本号到 18.0.1.4.0

---

## [18.0.1.1.0] - 2024 (Major Bug Fix)

### Fixed

#### 彻底解决无限循环和安装问题
- **将due_date字段改为非必填**，避免现有商机数据问题
- 移除create()方法中的默认值设置（30天后）
- 确保_compute_is_overdue()正确处理空值情况
- 原因：必填字段导致现有商机无法正常加载，触发无限循环

### Changed
- due_date现在是可选字段，建议用户手动填写
- 新建商机时如果有date_deadline会自动复制到due_date
- 不再自动设置默认值

### Important
- 安装后建议为重要商机手动设置Due Date
- 可以通过导入/导出批量设置Due Date

---

## [18.0.1.0.9] - 2024 (Critical Bug Fix)

### Fixed

#### 彻底解决无限循环问题
- 完全移除write()方法中的自动阶段移动逻辑
- 改为只通过定时任务来处理过期商机的阶段移动
- 在_check_and_move_to_overdue_stage()中使用直接SQL更新，完全避免触发ORM
- 原因：任何在write()中修改字段的操作都可能导致无限循环

### Changed
- 过期商机的阶段移动现在只通过定时任务执行（每天一次）
- 用户可以手动运行定时任务来立即更新过期商机

---

## [18.0.1.0.8] - 2024 (Bug Fix)

### Fixed

#### 无限循环问题
- 修复了write()方法中的无限循环问题
- 只在due_date变更且不是stage_id变更时才检查过期状态
- 在_check_and_move_to_overdue_stage()中使用with_context避免触发额外的write
- 原因：write()调用_check_and_move_to_overdue_stage()，后者修改stage_id又触发write()

### Changed
- 优化了过期检测逻辑，避免不必要的阶段移动

---

## [18.0.1.0.7] - 2024 (Bug Fix)

### Fixed

#### post_init_hook函数签名错误
- 修复了post_init_hook函数参数错误
- 改为接受单个参数 `env` 而不是 `(cr, registry)`
- 移除了不必要的 `env.cr.commit()`（Odoo会自动处理）
- 原因：Odoo 18的post_init_hook调用方式变化，直接传递env对象

---

## [18.0.1.0.6] - 2024 (Bug Fix)

### Fixed

#### post_init_hook导入错误
- 修复了post_init_hook函数未导入到模块命名空间的问题
- 在__init__.py中添加了 `from .hooks import post_init_hook`
- 原因：Odoo需要在模块的顶层命名空间中找到post_init_hook函数

---

## [18.0.1.0.5] - 2024 (Bug Fix)

### Fixed

#### 搜索视图filter定位错误
- 修复了搜索视图xpath定位错误
- 改用 `//filter[@name='filter_lost']` 作为锚点（而不是不存在的'won'）
- 改用 `//filter[@name='date_deadline']` 添加分组选项（而不是不存在的group_by组）
- 原因：Odoo 18的CRM搜索视图filter命名规则变化

---

## [18.0.1.0.4] - 2024 (Bug Fix)

### Fixed

#### Kanban视图继承错误
- 修复了Kanban视图xpath定位错误
- 改用 `//field[@name='stage_id']` 作为锚点（而不是不存在的date_deadline）
- 改用 `//field[@name='partner_id']` 后面插入日期信息
- 简化了日期显示的HTML结构
- 使用Odoo 18的Bootstrap 5类名（bg-danger, ms-1等）

---

## [18.0.1.0.3] - 2024 (Bug Fix)

### Fixed

#### 定时任务创建方式改进
- 移除了XML格式的定时任务配置（ir_cron_data.xml）
- 改用Python post_init_hook在安装后创建定时任务
- 避免了XML解析错误
- 更加灵活和可靠
- 如果创建失败，会给出提示，不影响模块安装

### Changed

#### 新增文件
- hooks.py：包含post_init_hook函数，用于安装后创建定时任务

---

## [18.0.1.0.2] - 2024 (Bug Fix)

### Fixed

#### 定时任务配置错误
- 修复了ir_cron_data.xml的XML解析错误
- 添加了必需的 `user_id` 字段（ref="base.user_root"）
- 修改了 `active` 和 `doall` 字段使用 `eval` 属性
- 移除了 `priority` 字段（非必需）
- 原因：Odoo 18对定时任务配置格式有严格要求

---

## [18.0.1.0.1] - 2024 (Bug Fix)

### Fixed

#### 权限配置错误
- 修复了安装时的权限组ID错误
- 将 `crm.group_crm_user` 改为 `sales_team.group_sale_salesman`
- 将 `crm.group_crm_manager` 改为 `sales_team.group_sale_manager`
- 原因：Odoo 18中CRM模块使用sales_team模块的权限组

#### 文档更新
- 更新了所有文档中的权限组说明
- 添加了BUGFIX_v1.0.1.md说明文档

---

## [18.0.1.0.0] - 2024

### Added

#### Lost阶段管理
- 新增Lost阶段，用于归类丢单的商机
- 点击Lost按钮时强制要求填写丢单原因
- 提供6个默认的丢单原因选项
- Lost原因可以在配置中自定义管理

#### DueDate阶段管理
- 新增DueDate (Overdue)阶段，用于归类过期商机
- 自动检测商机是否过期（当前日期 > Due Date）
- 过期商机自动移动到DueDate阶段
- 添加定时任务，每天自动检查并更新过期商机

#### Due Date字段
- 新增due_date字段，设为必填
- 创建商机时如果未提供due_date，使用date_deadline或默认30天后
- 自动跟踪Due Date的变更历史
- 记录上一次的Due Date（previous_due_date）
- 记录最后修订日期（due_date_revision_date）
- 计算是否过期（is_overdue）
- 计算过期天数（overdue_days）

#### Pipeline卡片视图增强
- 在Kanban卡片上显示创建日期
- 在Kanban卡片上显示Expected Closing日期
- 在Kanban卡片上显示Due Date
- 过期的Due Date显示为红色
- 显示过期天数徽章
- 显示最后修订日期

#### 筛选器和搜索
- 新增"已过期"筛选器，快速查看所有过期商机
- 新增"即将过期"筛选器，显示7天内到期的商机
- 新增按Due Date分组功能

#### 视图增强
- 在表单视图中添加Due Date字段
- 在Extra Information标签页中显示Due Date变更历史
- 在列表视图中添加Due Date、过期状态和过期天数列
- 过期商机在列表中显示为红色

#### 测试
- 添加完整的单元测试套件
- 测试Due Date必填验证
- 测试Due Date变更跟踪
- 测试过期检测逻辑
- 测试自动阶段移动
- 测试Lost原因必填

#### 文档
- 添加详细的README.md（英文）
- 添加使用指南.md（中文）
- 添加部署检查清单
- 添加HTML格式的模块描述
- 添加CHANGELOG.md

### Technical Details

#### Models
- 扩展crm.lead模型，添加Due Date相关字段和方法
- 扩展crm.stage模型，添加is_overdue_stage标记
- 扩展crm.lead.lost向导，强制要求填写丢单原因

#### Data Files
- crm_stage_data.xml: 创建Lost和DueDate阶段
- crm_lost_reason_data.xml: 创建默认丢单原因
- ir_cron_data.xml: 创建定时任务

#### Views
- crm_lead_views.xml: 扩展CRM Lead的表单、列表、Kanban和搜索视图
- crm_lead_lost_views.xml: 扩展Lost原因向导视图

#### Security
- ir.model.access.csv: 配置访问权限

### Dependencies
- crm (Odoo标准CRM模块)

### Compatibility
- Odoo 18.0

### License
- LGPL-3

---

## Future Enhancements (计划中的功能)

### 可能的未来改进
- [ ] 添加Due Date提醒通知
- [ ] 添加Due Date延期审批流程
- [ ] 添加丢单原因统计报表
- [ ] 添加过期商机自动分配功能
- [ ] 支持多级审批的Lost流程
- [ ] 添加Due Date批量修改工具
- [ ] 集成日历视图显示Due Date
- [ ] 添加Due Date预测功能（基于历史数据）
- [ ] 支持自定义过期规则
- [ ] 添加移动端优化

### 用户反馈收集
如果您有任何建议或需求，欢迎反馈。

---

**维护者：** Your Company  
**联系方式：** https://www.yourcompany.com
