# Simple Customer Care v1.3.4 - 变更汇总

## 📋 变更概述

将"负责CRM团队"从单选改为多选，支持一个客户同时属于多个销售团队。

## 🔧 修改的文件

### 1. 模型文件 (models/)

#### ✅ res_partner.py
**变更内容**:
- 将 `team_id` (Many2one) 改为 `team_ids` (Many2many)
- 移除 `computed_salesperson_id` 字段
- 移除 `_compute_salesperson` 方法

**代码变更**:
```python
# 旧代码
team_id = fields.Many2one('crm.team', string='负责CRM团队')
computed_salesperson_id = fields.Many2one('res.users', compute='_compute_salesperson')

# 新代码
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

#### ✅ simple_model.py
**变更内容**:
- 更新所有使用 `team_id` 的查询为 `team_ids`
- 更新过滤逻辑以支持多团队

**影响的方法**:
1. `_compute_dashboard_stats()` - 仪表板统计
2. `action_view_customers()` - 我的客户
3. `action_today_birthdays()` - 今日生日
4. `action_pending_followups()` - 待回访客户
5. `get_dashboard_stats()` - 统计数据

**代码变更示例**:
```python
# 旧代码
domain = [('team_id', 'in', user_teams.ids)]
if c.team_id and c.team_id.id in user_teams.ids

# 新代码
domain = [('team_ids', 'in', user_teams.ids)]
if any(team.id in user_teams.ids for team in c.team_ids)
```

### 2. 视图文件 (views/)

#### ✅ res_partner_views.xml
**变更内容**:
1. 客户关怀页签: 显示 `team_ids` 使用 `many2many_tags` widget
2. 注释掉 `user_id` (负责业务员) 字段
3. 所有列表视图: `team_id` → `team_ids`
4. 搜索视图: 更新搜索字段为 `team_ids`
5. 分组: 更新分组字段为 `team_ids`

**代码变更**:
```xml
<!-- 旧代码 -->
<field name="team_id"/>
<field name="user_id" string="负责业务员"/>

<!-- 新代码 -->
<field name="team_ids" widget="many2many_tags"/>
<!-- <field name="user_id" string="负责业务员"/> -->
```

#### ✅ reminder_views.xml
**变更内容**:
1. 移除表单中的 `user_id` (负责人) 字段
2. 更新客户选择的 domain 过滤

**代码变更**:
```xml
<!-- 旧代码 -->
<field name="user_id"/>
domain="[('is_company', '=', True), '|', '|', 
        ('team_id.user_id', '=', uid), 
        ('team_id.member_ids', 'in', [uid]), 
        ('user_id', '=', uid)]"

<!-- 新代码 -->
<!-- user_id 字段已移除 -->
domain="[('is_company', '=', True), '|', '|', 
        ('team_ids.user_id', '=', uid), 
        ('team_ids.member_ids', 'in', [uid]), 
        ('user_id', '=', uid)]"
```

#### ✅ visit_record_views.xml
**变更内容**:
- 更新客户选择的 domain 过滤

**代码变更**:
```xml
<!-- 旧代码 -->
domain="['|', '|', 
        ('team_id.user_id', '=', uid), 
        ('team_id.member_ids', 'in', [uid]), 
        ('user_id', '=', uid)]"

<!-- 新代码 -->
domain="['|', '|', 
        ('team_ids.user_id', '=', uid), 
        ('team_ids.member_ids', 'in', [uid]), 
        ('user_id', '=', uid)]"
```

### 3. 配置文件

#### ✅ __manifest__.py
**变更内容**:
- 版本号: `18.0.1.3.3` → `18.0.1.3.4`

## 📊 数据库变更

### 新增表
- `simple_customer_care_partner_team_rel` - 客户与团队的多对多关系表

### 表结构
```sql
CREATE TABLE simple_customer_care_partner_team_rel (
    partner_id INTEGER NOT NULL,
    team_id INTEGER NOT NULL,
    PRIMARY KEY (partner_id, team_id),
    FOREIGN KEY (partner_id) REFERENCES res_partner(id) ON DELETE CASCADE,
    FOREIGN KEY (team_id) REFERENCES crm_team(id) ON DELETE CASCADE
);
```

## 🎯 功能影响

### 新增功能
✅ 客户可以分配给多个销售团队
✅ 多个团队的成员都可以访问同一客户
✅ 仪表板统计包含所有相关团队的数据

### 移除功能
❌ 团队负责人字段（因多团队无单一负责人）
❌ 提醒表单中的负责人字段（不可编辑）

### 隐藏功能
💬 负责业务员字段（已注释，保留数据）

## 🔍 测试要点

### 必须测试
1. ✅ 客户分配多个团队
2. ✅ 不同团队成员查看共享客户
3. ✅ 仪表板统计数据准确性
4. ✅ 我的客户列表过滤
5. ✅ 今日生日客户过滤
6. ✅ 待回访客户过滤
7. ✅ 创建提醒时的客户选择
8. ✅ 创建访问记录时的客户选择

### 回归测试
1. ✅ 单团队客户仍然正常工作
2. ✅ 无团队客户的处理
3. ✅ 权限控制正常
4. ✅ 搜索和过滤功能

## 📝 升级注意事项

### 升级前
1. ⚠️ 备份数据库
2. ⚠️ 记录当前团队分配情况
3. ⚠️ 通知用户系统维护

### 升级后
1. ✅ 验证多团队功能
2. ✅ 检查数据完整性
3. ✅ 测试权限控制
4. ✅ 培训用户新功能

### 数据迁移
- 旧的 `team_id` 数据不会自动迁移
- 需要手动运行迁移脚本（如果需要）
- 参考 `UPGRADE_TO_V1.3.4_CN.md` 中的迁移脚本

## 🐛 已知问题

无

## 📚 相关文档

1. `VERSION_1.3.4_MULTI_TEAM_UPDATE.md` - 详细技术文档
2. `UPGRADE_TO_V1.3.4_CN.md` - 升级指南
3. `CHANGES_SUMMARY_V1.3.4.md` - 本文档

## 👥 参考实现

本次更新参考了 `customer_access_control` 模块的实现方式。

## 📞 技术支持

- **作者**: sander lin
- **网站**: https://www.kian.com.cn
- **版本**: 18.0.1.3.4
- **日期**: 2026-02-10
