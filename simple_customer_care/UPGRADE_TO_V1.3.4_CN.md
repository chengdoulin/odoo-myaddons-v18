# 升级到 Simple Customer Care v1.3.4 指南

## 升级概述

本次升级将"负责CRM团队"从单选改为多选，支持一个客户分配给多个销售团队。

## 主要变更

### 1. 字段变更
- ✅ **负责CRM团队**: 从单选改为多选（支持选择多个团队）
- ❌ **团队负责人**: 已移除（因为多团队没有单一负责人）
- 💬 **负责业务员**: 已在前端注释（保留字段，后续可能启用）
- ❌ **提醒负责人**: 从提醒表单中移除（该字段不可编辑）

### 2. 功能增强
- 客户可以同时属于多个销售团队
- 所有团队成员都可以看到和管理该客户
- 仪表板统计会包含所有相关团队的客户

## 升级前准备

### 1. 备份数据库
```bash
# 强烈建议在升级前备份数据库
# 可以使用 Odoo 自带的备份功能或数据库备份工具
```

### 2. 检查当前数据
- 查看有多少客户已分配团队
- 确认团队分配是否正确
- 记录特殊配置（如果有）

## 升级步骤

### 步骤 1: 停止 Odoo 服务
```bash
# Windows
# 停止 Odoo 服务

# Linux
sudo systemctl stop odoo
```

### 步骤 2: 更新模块文件
```bash
# 确保新版本的模块文件已经部署到服务器
# 文件路径: myaddons/simple_customer_care/
```

### 步骤 3: 启动 Odoo 服务
```bash
# Windows
# 启动 Odoo 服务

# Linux
sudo systemctl start odoo
```

### 步骤 4: 升级模块
1. 登录 Odoo
2. 进入 **应用** 菜单
3. 移除 **应用** 过滤器
4. 搜索 "Simple Customer Care"
5. 点击 **升级** 按钮
6. 等待升级完成

### 步骤 5: 验证升级
1. 打开任意客户记录
2. 进入 **客户关怀** 页签
3. 检查 **负责CRM团队** 字段是否可以选择多个团队
4. 检查 **团队负责人** 字段是否已消失
5. 检查 **负责业务员** 字段是否已隐藏

## 数据迁移

### 自动迁移
系统会自动创建新的关系表 `simple_customer_care_partner_team_rel`。

### 现有数据处理
如果客户之前有分配 `team_id`（单个团队），该数据**不会**自动迁移到 `team_ids`。

#### 手动迁移脚本（如果需要）
如果需要将现有的单团队数据迁移到多团队，可以在 Odoo 后台执行以下 Python 代码：

```python
# 在 Odoo 后台 -> 技术 -> Python 代码中执行

# 获取所有有 team_id 但没有 team_ids 的客户
partners = env['res.partner'].search([
    ('team_id', '!=', False),
    ('team_ids', '=', False)
])

# 将 team_id 迁移到 team_ids
for partner in partners:
    if partner.team_id:
        partner.write({
            'team_ids': [(4, partner.team_id.id)]
        })

print(f"已迁移 {len(partners)} 个客户的团队数据")
```

## 升级后配置

### 1. 分配多个团队
现在可以为客户分配多个团队：

1. 打开客户记录
2. 进入 **客户关怀** 页签
3. 在 **负责CRM团队** 字段中选择多个团队
4. 保存

### 2. 验证权限
确认不同团队的成员都能看到共享的客户：

1. 使用不同团队成员的账号登录
2. 检查 **我的客户** 列表
3. 确认可以看到分配给该团队的所有客户

### 3. 测试过滤功能
测试以下功能是否正常：

- ✅ 仪表板统计数据
- ✅ 我的客户列表
- ✅ 今日生日客户
- ✅ 待回访客户
- ✅ 创建提醒时的客户选择
- ✅ 创建访问记录时的客户选择

## 常见问题

### Q1: 升级后看不到"负责CRM团队"字段？
**A**: 刷新浏览器缓存（Ctrl+F5）或清除浏览器缓存后重新登录。

### Q2: 原来的团队分配数据丢失了？
**A**: 旧的 `team_id` 字段仍然存在于数据库中，但不再显示在界面上。需要使用上面的迁移脚本将数据迁移到 `team_ids`。

### Q3: 为什么"负责业务员"字段消失了？
**A**: 该字段已被注释（隐藏），但数据仍然保留。如果需要显示，可以在视图文件中取消注释。

### Q4: 如何恢复"团队负责人"字段？
**A**: 该字段已被完全移除，因为多团队模式下没有单一负责人。如果需要类似功能，建议使用"负责业务员"字段。

### Q5: 升级失败怎么办？
**A**: 
1. 检查 Odoo 日志文件查看错误信息
2. 恢复数据库备份
3. 联系技术支持

## 回滚步骤

如果升级后遇到问题，可以回滚到之前的版本：

### 步骤 1: 恢复数据库备份
```bash
# 使用备份恢复数据库
```

### 步骤 2: 恢复旧版本模块文件
```bash
# 将模块文件恢复到 v1.3.3 版本
```

### 步骤 3: 重启 Odoo 服务
```bash
sudo systemctl restart odoo
```

## 技术支持

如果在升级过程中遇到问题，请联系：

- **作者**: sander lin
- **网站**: https://www.kian.com.cn
- **邮箱**: [您的邮箱]

## 版本历史

- **v1.3.4** (2026-02-10): 支持多团队分配
- **v1.3.3** (2026-02-10): 添加访问记录客户过滤
- **v1.3.2** (之前): 基础功能

## 附录

### 新的数据结构

#### 关系表: simple_customer_care_partner_team_rel
```sql
CREATE TABLE simple_customer_care_partner_team_rel (
    partner_id INTEGER NOT NULL,
    team_id INTEGER NOT NULL,
    PRIMARY KEY (partner_id, team_id),
    FOREIGN KEY (partner_id) REFERENCES res_partner(id) ON DELETE CASCADE,
    FOREIGN KEY (team_id) REFERENCES crm_team(id) ON DELETE CASCADE
);
```

### 字段定义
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
