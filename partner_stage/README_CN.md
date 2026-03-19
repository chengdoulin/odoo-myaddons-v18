# Partner Stage - 联系人阶段管理

## 版本信息
- **当前版本**: 18.0.1.1.0
- **Odoo版本**: 18.0
- **作者**: Open Source Integrators, Odoo Community Association (OCA)
- **许可证**: AGPL-3

## 模块概述

Partner Stage模块为Odoo联系人管理添加了生命周期阶段功能，允许您跟踪和管理联系人从创建到归档的整个过程。

**🆕 新功能**: 现在包含业务单据确认验证功能！只有 Active 阶段的合作伙伴才能确认销售订单、采购订单、库存调拨、发票和 CRM 商机。

## 主要功能

### 1. 联系人阶段
- **Draft（草稿）**: 新创建的联系人，待审核
- **Active（活跃）**: 已审核通过的联系人，可正常使用
- **Inactive（非活跃）**: 已归档或不再合作的联系人

### 2. 业务单据验证 🆕
只有 **Active** 阶段的合作伙伴才能确认以下单据：
- ✅ 销售订单（Sale Order）
- ✅ 采购订单（Purchase Order）
- ✅ 库存调拨（Stock Picking）
- ✅ 发票/账单（Invoice/Bill）
- ✅ CRM 商机（CRM Opportunity）

**Draft** 阶段的合作伙伴只能保存单据为草稿，不能确认。

### 3. 阶段显示
- **列表视图**: 以彩色徽章显示阶段状态
  - Draft: 蓝色
  - Active: 绿色
  - Inactive: 灰色
- **表单视图**: 右上角显示阶段状态栏
- **看板视图**: 支持按阶段分组

### 4. 批量操作
提供三个批量操作功能（需要Partner Stage Manager权限）：
- **Set Stage to Draft**: 批量设置为草稿状态
- **Set Stage to Active**: 批量设置为活跃状态
- **Set Stage to Inactive**: 批量设置为非活跃状态

### 5. 权限控制
- **Partner Stage Manager**: 专门的权限组，控制阶段变更权限
- 普通用户只能查看阶段，不能修改
- 只有拥有Partner Stage Manager权限的用户才能使用批量操作

## 安装说明

### 依赖模块
- `contacts`: Odoo标准联系人模块
- `sale`: 销售管理（用于销售订单验证）
- `purchase`: 采购管理（用于采购订单验证）
- `stock`: 库存管理（用于库存调拨验证）
- `account`: 会计（用于发票/账单验证）
- `crm`: 客户关系管理（用于商机验证）

### 安装步骤
1. 将模块放置在Odoo addons目录中
2. 更新应用列表
3. 搜索"Partner Stage"
4. 点击安装

### 升级说明
如果从旧版本升级，模块会自动：
- 将Draft设置为默认阶段
- 为现有阶段设置默认颜色
- 保持现有联系人的阶段不变

## 配置说明

### 1. 配置阶段
进入：**联系人 → 配置 → Contact Stages**

可以配置：
- 阶段名称
- 关联状态（Draft/Approved/Archived）
- 排序顺序
- 是否为默认阶段
- 颜色（用于显示）

### 2. 分配权限
进入：**设置 → 用户与公司 → 用户**

为需要管理阶段的用户勾选：
- **Partner Stage Manager** 权限

## 使用场景

### 场景1: 新客户审核流程
1. 销售人员创建新客户 → 自动设置为Draft
2. 管理员审核客户信息
3. 审核通过后，使用批量操作设置为Active

### 场景2: 客户归档
1. 选择不再合作的客户
2. 使用批量操作"Set Stage to Inactive"
3. 客户被标记为非活跃状态

### 场景3: 按阶段筛选
1. 在联系人列表中，使用"分组"功能
2. 选择"按Stage分组"
3. 快速查看各阶段的联系人数量

## 技术说明

### 数据模型

#### res.partner.stage
- `name`: 阶段名称
- `state`: 关联状态（draft/confirmed/cancel）
- `sequence`: 排序
- `is_default`: 是否为默认阶段
- `color`: 颜色索引
- `fold`: 是否折叠
- `active`: 是否启用

#### res.partner (扩展)
- `stage_id`: Many2one → res.partner.stage
- `state`: Selection (related字段，自动同步)

### 关键方法

#### action_set_stage_draft/active/inactive()
批量设置阶段的方法，包含权限检查和状态同步。

#### write()
重写write方法，添加权限检查，防止未授权的阶段修改。

### Migration脚本
- **18.0.1.0.2**: 设置Draft为默认阶段
- **18.0.1.0.3**: 为阶段设置默认颜色

## 📚 详细文档

- **[安装指南](INSTALLATION_CN.md)** - 详细的安装和配置说明
- **[功能说明](README_PARTNER_VALIDATION_CN.md)** - 业务验证功能完整说明
- **[快速指南](BUSINESS_VALIDATION_QUICKSTART_CN.md)** - 快速上手指南
- **[升级指南](UPGRADE_FROM_KIAN_PARTNER_APPROVE_CN.md)** - 从 kian_partner_approve 升级
- **[更新日志](CHANGELOG.md)** - 版本更新历史

## 版本历史

### 18.0.1.1.0 (2025-11-27) 🆕
- ✨ 添加业务单据确认验证功能
- ✨ 支持销售订单、采购订单、库存、发票、CRM 验证
- 📝 添加完整的中文文档
- 🔧 添加数据迁移工具
- 🔄 替代 kian_partner_approve 模块功能

### 18.0.1.0.9 (2025-11-27)
- 修复批量操作后state字段不同步的问题
- 确保阶段颜色正确显示

### 18.0.1.0.8 (2025-11-27)
- 修复批量操作返回值错误
- 改进错误处理

### 18.0.1.0.7 (2025-11-27)
- 添加权限控制到批量操作
- 移除表单中的快捷按钮

### 18.0.1.0.6 (2025-11-27)
- 添加Partner Stage Manager权限组
- 实现阶段修改权限控制

### 18.0.1.0.5 (2025-11-27)
- 添加批量操作功能
- 优化表单布局

### 18.0.1.0.3 (2025-11-27)
- 添加颜色字段到阶段模型
- 优化列表和看板视图显示

### 18.0.1.0.2 (2025-11-27)
- 修改默认阶段为Draft
- 添加migration脚本

### 18.0.1.0.1
- 初始版本，从17.0升级到18.0

## 支持与反馈

如有问题或建议，请联系模块维护者。

## 许可证

AGPL-3.0 - 详见LICENSE文件
