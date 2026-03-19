# Simple Customer Care v1.3.4 - Multi-Team Support Update

## 版本信息
- **版本号**: 18.0.1.3.4
- **更新日期**: 2026-02-10
- **更新类型**: 功能增强

## 更新概述

本次更新将"负责CRM团队"字段从单选（Many2one）改为多选（Many2many），支持一个客户可以被分配给多个销售团队。同时优化了界面显示，移除了不必要的字段。

## 主要变更

### 1. 数据模型变更

#### res.partner.py
- **变更**: `team_id` (Many2one) → `team_ids` (Many2many)
- **关系表**: `simple_customer_care_partner_team_rel`
- **字段配置**:
  ```python
  team_ids = fields.Many2many(
      comodel_name='crm.team',
      relation='simple_customer_care_partner_team_rel',
      column1='partner_id',
      column2='team_id',
      string='负责CRM团队',
      tracking=True,
      help='负责此客户的CRM团队，可以选择多个团队'
  )
  ```
- **移除字段**: 
  - `computed_salesperson_id` (团队负责人)
  - 相关的 `_compute_salesperson` 方法

### 2. 过滤逻辑更新

#### simple_model.py
所有使用 `team_id` 的查询都已更新为 `team_ids`：

- `_compute_dashboard_stats()`: 统计数据计算
- `action_view_customers()`: 我的客户列表
- `action_today_birthdays()`: 今日生日客户
- `action_pending_followups()`: 待回访客户
- `get_dashboard_stats()`: 仪表板统计

**过滤逻辑示例**:
```python
# 旧逻辑
domain = [('team_id', 'in', user_teams.ids)]

# 新逻辑
domain = [('team_ids', 'in', user_teams.ids)]
```

**生日客户过滤**:
```python
# 旧逻辑
if c.team_id and c.team_id.id in user_teams.ids

# 新逻辑
if any(team.id in user_teams.ids for team in c.team_ids)
```

### 3. 视图更新

#### res_partner_views.xml
- **客户关怀页签**: 显示 `team_ids` 使用 `many2many_tags` widget
- **负责业务员**: 已注释（保留以备后用）
- **列表视图**: 所有列表视图中的 `team_id` 改为 `team_ids`
- **搜索视图**: 搜索字段更新为 `team_ids`
- **分组**: 分组字段更新为 `team_ids`

#### reminder_views.xml
- **移除字段**: 从提醒表单中移除 `user_id`（负责人）字段
- **客户过滤**: 更新 domain 使用 `team_ids`:
  ```xml
  domain="[('is_company', '=', True), '|', '|', 
          ('team_ids.user_id', '=', uid), 
          ('team_ids.member_ids', 'in', [uid]), 
          ('user_id', '=', uid)]"
  ```

#### visit_record_views.xml
- **客户过滤**: 更新 domain 使用 `team_ids`:
  ```xml
  domain="['|', '|', 
          ('team_ids.user_id', '=', uid), 
          ('team_ids.member_ids', 'in', [uid]), 
          ('user_id', '=', uid)]"
  ```

### 4. Context 更新

**默认团队设置**:
```python
# 旧方式
'default_team_id': user_teams[0].id if user_teams else False

# 新方式
'default_team_ids': [(6, 0, user_teams.ids)] if user_teams else False
```

## 功能影响

### 正面影响
1. **灵活性提升**: 客户可以同时属于多个销售团队
2. **权限管理**: 多个团队的成员都可以访问同一客户
3. **数据准确性**: 更符合实际业务场景（一个客户可能由多个团队共同服务）

### 需要注意
1. **数据迁移**: 现有的 `team_id` 数据需要迁移到 `team_ids`
2. **权限检查**: 所有基于团队的权限检查都已更新
3. **界面显示**: 使用 `many2many_tags` widget 显示多个团队

## 升级步骤

1. **备份数据库**
   ```bash
   # 建议在升级前备份数据库
   ```

2. **更新模块**
   ```bash
   # 重启 Odoo 服务
   # 在应用列表中升级 Simple Customer Care 模块
   ```

3. **数据迁移**
   - 系统会自动创建新的关系表 `simple_customer_care_partner_team_rel`
   - 现有的 `team_id` 数据需要手动迁移（如果有）

4. **验证功能**
   - 检查仪表板统计数据
   - 测试客户过滤功能
   - 验证提醒和访问记录的客户选择

## 参考实现

本次更新参考了 `customer_access_control` 模块的多团队实现方式：
- 使用 Many2many 关系
- 自定义关系表名称
- 支持多团队权限过滤

## 技术细节

### Many2many 字段配置
```python
team_ids = fields.Many2many(
    comodel_name='crm.team',              # 关联模型
    relation='simple_customer_care_partner_team_rel',  # 关系表名
    column1='partner_id',                 # 当前模型的列名
    column2='team_id',                    # 关联模型的列名
    string='负责CRM团队',
    tracking=True,
    help='负责此客户的CRM团队，可以选择多个团队'
)
```

### Domain 过滤语法
```python
# 检查用户是否在任何一个团队中
('team_ids.user_id', '=', uid)           # 用户是团队负责人
('team_ids.member_ids', 'in', [uid])    # 用户是团队成员
('user_id', '=', uid)                    # 用户是直接负责人
```

### Python 过滤逻辑
```python
# 检查客户的任何一个团队是否在用户团队列表中
if any(team.id in user_teams.ids for team in c.team_ids)
```

## 测试建议

1. **基本功能测试**
   - 创建客户并分配多个团队
   - 验证不同团队成员都能看到该客户
   - 测试仪表板统计数据的准确性

2. **过滤功能测试**
   - 测试"我的客户"列表
   - 测试"今日生日"过滤
   - 测试"待回访客户"过滤
   - 测试创建提醒时的客户选择
   - 测试创建访问记录时的客户选择

3. **权限测试**
   - 测试团队成员权限
   - 测试团队负责人权限
   - 测试非团队成员的访问限制

## 已知问题

无

## 后续计划

1. 考虑添加数据迁移脚本（如果需要从旧版本升级）
2. 可能需要添加批量分配团队的功能
3. 考虑添加团队变更历史记录

## 联系方式

如有问题，请联系：
- 作者: sander lin
- 网站: https://www.kian.com.cn
