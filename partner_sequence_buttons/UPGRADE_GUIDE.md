# 升级指南 - v18.0.2.0.0

## 升级说明

本次升级将 partner_sequence_buttons 模块从 v18.0.1.0.0 升级到 v18.0.2.0.0，主要变更是增加了供应商类型分类功能。

## 主要变更

### 1. 新增功能
- 新增 `vendor_type` 字段，用于区分供应商类型
  - **对公（公司）**：company
  - **对私（个人）**：individual

### 2. 编号格式变更
- **旧版本**：所有供应商统一使用 V + 5位数字（V00001）
- **新版本**：
  - 对公供应商：S + 4位数字（S0001）
  - 对私供应商：SP + 3位数字（SP001）

### 3. 序列变更
- **删除**：partner.vendor.code（V前缀序列）
- **新增**：
  - partner.vendor.company.code（S前缀序列）
  - partner.vendor.individual.code（SP前缀序列）

## 升级步骤

### 1. 备份数据库
```bash
# 备份数据库
pg_dump -U odoo -d your_database > backup_before_upgrade.sql
```

### 2. 更新模块代码
将新版本的模块代码替换到 addons 目录：
```bash
cp -r partner_sequence_buttons /path/to/odoo/addons/
```

### 3. 升级模块
在 Odoo 后台：
1. 进入 **应用** 菜单
2. 移除 "应用" 过滤器
3. 搜索 "Partner Sequence Buttons"
4. 点击 **升级** 按钮

或使用命令行：
```bash
python odoo-bin -c config/odoo.conf -d your_database -u partner_sequence_buttons --stop-after-init
```

### 4. 数据迁移（可选）

如果您已有使用旧版本生成的供应商编号（V前缀），可以选择：

#### 选项 A：保留现有编号
现有的 V 前缀编号可以继续使用，新生成的供应商编号将使用新格式（S/SP）。

#### 选项 B：批量更新现有编号
如果需要将现有的 V 前缀编号转换为新格式，可以执行以下步骤：

1. 为现有供应商设置类型：
```python
# 在 Odoo shell 中执行
partners = env['res.partner'].search([('is_vendor', '=', True), ('ref', 'like', 'V%')])
for partner in partners:
    # 根据实际情况设置类型
    # 这里需要根据您的业务逻辑判断是对公还是对私
    partner.vendor_type = 'company'  # 或 'individual'
```

2. 清空旧编号并重新生成：
```python
# 清空参考字段
partners.write({'ref': False})

# 然后在界面上逐个点击"生成供应商编号"按钮
# 或批量生成（需要自定义脚本）
```

## 注意事项

### 1. 现有供应商处理
- 升级后，现有供应商的 `vendor_type` 字段为空
- 在生成新编号前，必须先选择供应商类型
- 建议在升级后立即为现有供应商设置类型

### 2. 编号连续性
- 新序列从 0001/001 开始
- 如果需要保持编号连续性，可以在序列设置中调整起始编号

### 3. 报表和集成
- 如果有使用供应商编号的报表或外部集成，需要更新相关逻辑以支持新格式

### 4. 用户培训
- 通知用户新的编号规则
- 培训用户如何选择供应商类型

## 回滚方案

如果升级后遇到问题，可以回滚到旧版本：

### 1. 恢复数据库
```bash
psql -U odoo -d your_database < backup_before_upgrade.sql
```

### 2. 恢复旧版本代码
```bash
# 恢复旧版本的模块代码
cp -r partner_sequence_buttons_v1.0.0 /path/to/odoo/addons/partner_sequence_buttons
```

### 3. 重启 Odoo
```bash
systemctl restart odoo
```

## 验证升级

升级完成后，请验证以下功能：

1. ✅ 客户编号生成正常（C前缀）
2. ✅ 供应商类型字段显示正常
3. ✅ 对公供应商编号生成正常（S前缀，4位数字）
4. ✅ 对私供应商编号生成正常（SP前缀，3位数字）
5. ✅ 未选择供应商类型时提示正常
6. ✅ 现有数据未受影响

## 技术支持

如果在升级过程中遇到问题，请联系技术支持并提供：
- Odoo 版本
- 错误日志
- 升级步骤
- 数据库备份时间

---

**升级前请务必备份数据库！**
