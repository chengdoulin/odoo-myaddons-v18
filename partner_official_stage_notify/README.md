# Partner Official Stage Notification

版本: 18.0.1.1.0 | 作者: sander lin | 许可证: LGPL-3

## 概述

本模块为 Odoo 18 提供客户"正式合作"阶段管理功能。通过一个按钮将客户从"潜在客户"状态变更为"正式合作"状态，变更前自动验证必填字段，变更成功后向财务团队发送邮件通知。

## 功能特性

- 客户合作阶段管理（潜在客户 / 正式合作）
- 点击"设为正式合作"按钮时验证必填字段，字段未填则阻止变更
- 变更成功后自动发送邮件通知给公司财务人员
- 联系人列表视图显示"合作阶段"列
- 多公司支持，每个公司独立配置财务通知人员

## 与 partner_stage 模块的关系

本模块**依赖** `partner_stage` 模块，两者紧密配合：

| 功能 | partner_stage | 本模块 |
|------|--------------|--------|
| 客户阶段流程管理 | ✅ 提供（草稿→激活等） | — |
| 必填字段配置 | ✅ 在阶段中配置（客户类型/供应商类型） | 读取并使用 |
| 正式合作状态标记 | — | ✅ `is_official_cooperation` 布尔字段 |
| 必填字段验证 | ✅ `_check_required_fields()` 方法 | ✅ 调用此方法 |
| 财务邮件通知 | — | ✅ 发送邮件 |

**关键依赖点：**
- 必填字段验证通过 `partner_stage.partner_stage_active` 这个 XML ID 获取"激活"阶段
- 调用 `partner_stage` 模块的 `_check_required_fields(stage_id)` 方法执行验证
- 必填字段在 `partner_stage` 的阶段配置中设置（必填字段(客户类型) / 必填字段(供应商类型)）

## 主要技术实现

### 数据模型

**res.partner 扩展字段：**
```python
is_official_cooperation = fields.Boolean()       # 是否正式合作（核心状态字段）
cooperation_stage = fields.Selection(            # 计算字段，用于列表视图显示
    [('potential', '潜在客户'), ('official', '正式合作')],
    compute='_compute_cooperation_stage'         # 不存储，动态计算
)
is_official_notification_sent = fields.Boolean() # 通知是否已发送
```

**res.company 扩展字段：**
```python
finance_notification_partner_ids = fields.Many2many('res.partner')  # 财务通知人员
partner_official_required_field_ids = fields.Many2many('ir.model.fields')  # 备用必填字段配置
```

### 核心方法

**`_validate_required_fields()`**
- 通过 `env.ref('partner_stage.partner_stage_active')` 获取激活阶段
- 调用 `partner_stage` 模块的 `_check_required_fields(stage_id)` 执行验证
- 根据客户类型（`is_customer` / `is_vendor`）检查对应的必填字段
- 字段未填时抛出 `ValidationError` 阻止变更

**`_send_official_notification()`**
- 从公司设置获取财务通知人员列表
- 使用邮件模板 `mail_template_official_cooperation` 发送邮件
- 使用 `force_send=True` 立即发送（进入 Odoo 邮件队列）
- 返回成功发送的邮箱列表

**`action_set_official_cooperation()`**
- 按钮触发方法，执行完整流程：验证 → 写入状态 → 发送邮件
- 返回 `ir.actions.act_window` 动作重新加载表单（使按钮立即消失）

### 视图设计

- 表单视图：`is_official_cooperation=False` 时显示"设为正式合作"按钮
- 表单视图：`is_official_cooperation=True` 时显示"正式合作"绿色徽章
- 列表视图：继承 `base.view_partner_tree`，在 `complete_name` 后插入 `cooperation_stage` 列

### 邮件模板

模板 XML ID: `partner_official_stage_notify.mail_template_official_cooperation`
- 模型: `res.partner`
- 主题: `新正式合作客户: ${object.name}`
- 使用 Jinja2 语法渲染客户信息

## 安装与配置

### 安装
```bash
python odoo-bin -c config/od18.conf -u partner_official_stage_notify -d <database>
```

### 配置步骤
1. **配置必填字段**：进入 `partner_stage` 模块的阶段配置，在"激活"阶段的"必填字段(客户类型)"中添加所需字段
2. **配置财务通知人员**：设置 → 公司 → 选择公司 → "Partner Official Cooperation" 标签页 → 添加财务人员
3. **配置 SMTP**：设置 → 技术 → 邮件 → 发件服务器，配置 SMTP 后邮件才能正常发出

## 常见问题

**Q: 点击按钮没有验证提示？**
A: 检查 `partner_stage` 模块的"激活"阶段是否配置了必填字段，XML ID 必须是 `partner_stage.partner_stage_active`。

**Q: 邮件发送失败？**
A: 检查设置 → 技术 → 邮件 → 已发送邮件，查看失败原因。通常是未配置 SMTP 服务器。

**Q: 如何重置为潜在客户？**
A: 目前 `is_official_cooperation` 字段设为 `readonly=True`，如需重置请通过开发者模式直接修改字段值。

## 依赖模块

- `base` - Odoo 基础模块
- `contacts` - 联系人模块
- `mail` - 邮件功能
- `partner_stage` - 客户阶段管理（必须安装）
