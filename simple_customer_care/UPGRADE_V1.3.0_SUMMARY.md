# Simple Customer Care 模块升级总结 v18.0.1.3.0

## 🎯 升级概述

本次升级主要实现了以下四个核心需求：

1. **负责业务员 → 负责CRM团队**：支持团队协作，团队成员都能看到分配给团队的客户
2. **生日信息字段优化**：仅在个人类型客户显示生日相关字段
3. **关怀提醒和访问记录优化**：仅在公司类型客户显示，并移除生日提醒类型
4. **仪表盘功能增强**：在快速操作中新增"创建提醒"按钮

## 📋 详细变更内容

### 1. 数据模型变更

#### res.partner.py 变更
- **新增字段**：`team_id` (负责CRM团队)
- **字段修改**：`salesperson_id` 改为计算字段，从CRM团队自动计算
- **新增方法**：`_compute_salesperson_id()` 用于计算负责业务员

```python
# 新增CRM团队字段
team_id = fields.Many2one(
    'crm.team',
    string='负责CRM团队',
    help='负责此客户的CRM团队'
)

# 业务员字段改为计算字段
salesperson_id = fields.Many2one(
    'res.users',
    string='负责业务员',
    compute='_compute_salesperson_id',
    store=True,
    help='从CRM团队计算得出的负责业务员'
)
```

#### customer_care_reminder.py 变更
- **移除选项**：提醒类型中移除 `('birthday', '生日提醒')`
- **保留选项**：`('followup', '回访提醒')` 和 `('custom', '自定义提醒')`
- **删除方法**：`create_birthday_reminder()` 和 `generate_birthday_reminders()`
- **修改方法**：`generate_followup_reminders()` 只针对公司客户

#### simple_model.py 变更
- **权限逻辑升级**：所有统计和查询方法都支持基于CRM团队的权限控制
- **团队成员访问**：团队中的任何成员都能看到分配给团队的客户数据

### 2. 视图界面变更

#### res_partner_views.xml 变更
- **基本信息组**：
  - 新增 `team_id` 字段显示
  - `salesperson_id` 设为只读
- **生日信息组**：
  - 添加 `invisible="is_company"` 属性，仅个人客户显示
- **关怀提醒组**：
  - 添加 `invisible="not is_company"` 属性，仅公司客户显示
- **访问记录组**：
  - 添加 `invisible="not is_company"` 属性，仅公司客户显示

#### views_dynamic.xml 变更
- **快速操作按钮**：新增"创建提醒"按钮
```xml
<button type="object" name="action_create_reminder" class="btn btn-success btn-lg">
    ➕ 创建提醒
</button>
```

#### reminder_views.xml 变更
- **搜索过滤器**：移除"生日提醒"过滤器，新增"自定义提醒"过滤器

### 3. 模块依赖变更

#### __manifest__.py 变更
- **版本升级**：`18.0.1.2.1` → `18.0.1.3.0`
- **新增依赖**：添加 `'crm'` 模块依赖以支持CRM团队功能

```python
'depends': [
    'base',
    'contacts',
    'crm',  # 新增
],
```

## 🔧 技术实现细节

### 1. 团队权限控制机制

```python
# 获取用户所在的CRM团队
user_teams = self.env['crm.team'].search([
    '|', ('user_id', '=', user_id), ('member_ids', 'in', [user_id])
])

# 基于团队的数据过滤
if user_teams:
    domain = [('team_id', 'in', user_teams.ids)]
else:
    domain = [('salesperson_id', '=', user_id)]
```

### 2. 条件显示逻辑

```xml
<!-- 生日信息仅个人客户显示 -->
<group string="生日信息" invisible="is_company">
    <field name="birthday_month"/>
    <field name="birthday_day"/>
    <field name="birthday_full"/>
</group>

<!-- 关怀提醒仅公司客户显示 -->
<group string="关怀提醒" invisible="not is_company">
    <field name="care_reminder_ids" nolabel="1">
        <!-- ... -->
    </field>
</group>
```

### 3. 计算字段实现

```python
@api.depends('team_id')
def _compute_salesperson_id(self):
    """从CRM团队计算负责业务员"""
    for record in self:
        if record.team_id and record.team_id.user_id:
            record.salesperson_id = record.team_id.user_id
        else:
            record.salesperson_id = False
```

## 📊 业务逻辑变更

### 1. 客户分配逻辑
- **原逻辑**：客户直接分配给业务员
- **新逻辑**：客户分配给CRM团队，团队负责人自动成为负责业务员
- **兼容性**：保留原有的业务员字段，确保数据兼容

### 2. 权限访问逻辑
- **原逻辑**：用户只能看到直接分配给自己的客户
- **新逻辑**：用户可以看到分配给自己所在团队的所有客户
- **回退机制**：如果用户不在任何团队，仍使用原有的个人分配逻辑

### 3. 字段显示逻辑
- **生日字段**：`is_company = False` 时显示（个人客户）
- **提醒/访问记录**：`is_company = True` 时显示（公司客户）
- **提醒类型**：移除生日提醒，保留回访提醒和自定义提醒

## 🚀 升级后的功能特性

### 1. 团队协作增强
- ✅ 支持CRM团队分配客户
- ✅ 团队成员共享客户数据访问权限
- ✅ 自动计算团队负责人为客户业务员
- ✅ 仪表板统计基于团队数据

### 2. 界面优化
- ✅ 个人客户专注生日管理
- ✅ 公司客户专注商务关怀（提醒、访问记录）
- ✅ 简化提醒类型，移除不适用的生日提醒
- ✅ 新增快速创建提醒功能

### 3. 数据一致性
- ✅ 保持向后兼容性
- ✅ 自动数据计算和同步
- ✅ 权限控制更加精确

## 📝 升级注意事项

### 1. 数据迁移
- 现有客户的 `salesperson_id` 将保持不变
- 建议为现有客户设置合适的 `team_id`
- 计算字段会自动更新，无需手动干预

### 2. 用户培训
- 用户需要了解新的团队分配机制
- 生日信息和关怀提醒的显示逻辑已改变
- 新增的"创建提醒"快速操作按钮

### 3. 权限配置
- 确保用户被正确分配到CRM团队
- 团队负责人设置会影响客户的业务员分配
- 不在任何团队的用户仍可使用个人分配模式

## 🔄 升级命令

```bash
# 升级模块
python odoo-bin -u simple_customer_care -d your_database

# 如需强制升级
python odoo-bin -u simple_customer_care -d your_database --stop-after-init
```

## 📞 技术支持

如在升级过程中遇到问题，请联系：
- 开发者：Sander Lin
- 技术支持：Kian Company
- 网站：https://www.kian.com.cn

---

**升级完成！** 🎉 Simple Customer Care v18.0.1.3.0 现已支持团队协作和优化的客户关怀体验。