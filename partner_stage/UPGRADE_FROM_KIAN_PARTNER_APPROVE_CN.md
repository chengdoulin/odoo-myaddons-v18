# 从 kian_partner_approve 升级到 partner_stage 指南

## 概述

本指南帮助您从 `kian_partner_approve` 模块迁移到增强版的 `partner_stage` 模块。

## 为什么要升级？

### kian_partner_approve 的局限性
- ❌ 只有两个固定状态（Draft/Approved）
- ❌ 不支持自定义阶段
- ❌ 不是 OCA 标准模块
- ❌ 扩展性差

### partner_stage 的优势
- ✅ 灵活的多阶段系统（Draft/Active/Inactive，可扩展）
- ✅ OCA 标准模块，社区支持
- ✅ 更好的可扩展性
- ✅ 包含所有原有的业务验证功能
- ✅ 更好的权限控制
- ✅ 批量操作支持

## 功能对比

| 功能 | kian_partner_approve | partner_stage |
|------|---------------------|---------------|
| 合作伙伴状态管理 | ✓ | ✓ |
| 销售订单验证 | ✓ | ✓ |
| 采购订单验证 | ✓ | ✓ |
| 库存调拨验证 | ✓ | ✓ |
| 发票/账单验证 | ✓ | ✓ |
| CRM 商机验证 | ✗ | ✓ |
| 自定义阶段 | ✗ | ✓ |
| 批量操作 | ✗ | ✓ |
| 颜色标识 | ✗ | ✓ |
| 看板视图 | ✗ | ✓ |
| OCA 标准 | ✗ | ✓ |

## 升级步骤

### 步骤 1：备份数据
```bash
# 备份数据库
pg_dump your_database > backup_before_upgrade.sql

# 或使用 Odoo 备份功能
# 设置 → 数据库管理 → 备份
```

### 步骤 2：记录现有数据
```sql
-- 查看当前有多少合作伙伴处于各个状态
SELECT state, COUNT(*) 
FROM res_partner 
WHERE state IS NOT NULL 
GROUP BY state;

-- 导出合作伙伴状态数据（可选）
COPY (
    SELECT id, name, state 
    FROM res_partner 
    WHERE state IS NOT NULL
) TO '/tmp/partner_states.csv' CSV HEADER;
```

### 步骤 3：卸载 kian_partner_approve
```
1. 进入 Odoo → 应用
2. 搜索 "Kian Partner Approval"
3. 点击 "卸载"
4. 确认卸载
```

**注意**：卸载后，`res_partner.state` 字段会被保留在数据库中（Odoo 不会自动删除字段）。

### 步骤 4：安装/升级 partner_stage
```
1. 进入 Odoo → 应用
2. 更新应用列表
3. 搜索 "Partner Stage"
4. 点击 "安装" 或 "升级"
```

### 步骤 5：数据迁移

#### 方法 A：使用 SQL 脚本（推荐）
```sql
-- 1. 获取阶段 ID
SELECT id, name, state FROM res_partner_stage;

-- 假设结果为：
-- id | name     | state
-- 1  | Draft    | draft
-- 2  | Active   | confirmed
-- 3  | Inactive | cancel

-- 2. 迁移数据
-- 将 approved 状态的合作伙伴设为 Active 阶段
UPDATE res_partner 
SET stage_id = 2  -- Active 阶段的 ID
WHERE state = 'approved';

-- 将 draft 状态的合作伙伴设为 Draft 阶段
UPDATE res_partner 
SET stage_id = 1  -- Draft 阶段的 ID
WHERE state = 'draft';

-- 3. 验证迁移结果
SELECT 
    rp.state as old_state,
    rps.name as new_stage,
    rps.state as new_state,
    COUNT(*) as count
FROM res_partner rp
LEFT JOIN res_partner_stage rps ON rp.stage_id = rps.id
GROUP BY rp.state, rps.name, rps.state;
```

#### 方法 B：使用 Python 脚本
创建文件 `migrate_partner_approve_to_stage.py`：

```python
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import odoorpc

# 连接到 Odoo
odoo = odoorpc.ODOO('localhost', port=8069)
odoo.login('your_database', 'admin', 'admin_password')

# 获取模型
Partner = odoo.env['res.partner']
Stage = odoo.env['res.partner.stage']

# 获取阶段
draft_stage = Stage.search([('state', '=', 'draft')], limit=1)[0]
active_stage = Stage.search([('state', '=', 'confirmed')], limit=1)[0]

# 迁移 approved 状态的合作伙伴
approved_partners = Partner.search([('state', '=', 'approved')])
if approved_partners:
    Partner.write(approved_partners, {'stage_id': active_stage})
    print(f"迁移了 {len(approved_partners)} 个 approved 合作伙伴到 Active 阶段")

# 迁移 draft 状态的合作伙伴
draft_partners = Partner.search([('state', '=', 'draft')])
if draft_partners:
    Partner.write(draft_partners, {'stage_id': draft_stage})
    print(f"迁移了 {len(draft_partners)} 个 draft 合作伙伴到 Draft 阶段")

print("迁移完成！")
```

运行脚本：
```bash
python3 migrate_partner_approve_to_stage.py
```

### 步骤 6：验证功能

#### 6.1 验证合作伙伴阶段
```
1. 进入 联系人 → 联系人
2. 检查每个合作伙伴的阶段是否正确
3. 确认颜色标识显示正常：
   - Draft = 蓝色
   - Active = 绿色
   - Inactive = 灰色
```

#### 6.2 验证销售订单
```
1. 创建一个 Draft 阶段的测试客户
2. 创建销售订单
3. 尝试确认 → 应该报错
4. 将客户设为 Active
5. 再次确认 → 应该成功
```

#### 6.3 验证采购订单
```
1. 创建一个 Draft 阶段的测试供应商
2. 创建采购订单
3. 尝试确认 → 应该报错
4. 将供应商设为 Active
5. 再次确认 → 应该成功
```

#### 6.4 验证其他单据
- 库存调拨验证
- 发票过账验证
- CRM 商机赢单验证

### 步骤 7：清理旧数据（可选）

如果确认迁移成功，可以清理旧的 state 字段：

```sql
-- 注意：这是不可逆操作，请确保已备份！

-- 1. 检查是否还有其他模块使用 res_partner.state
SELECT * FROM ir_model_fields 
WHERE model = 'res.partner' AND name = 'state';

-- 2. 如果确认只有旧模块使用，可以删除字段定义
-- （Odoo 不会自动删除数据库列，需要手动处理）
```

## 状态映射表

| kian_partner_approve | partner_stage | 说明 |
|---------------------|---------------|------|
| `state='draft'` | `stage_id=Draft, state='draft'` | 草稿状态 |
| `state='approved'` | `stage_id=Active, state='confirmed'` | 已批准/激活 |
| - | `stage_id=Inactive, state='cancel'` | 新增：停用状态 |

## 权限配置

### kian_partner_approve 权限组
- `group_partner_approve` - 合作伙伴审批权限

### partner_stage 权限组
- `group_partner_stage_manager` - 合作伙伴阶段管理权限

**迁移权限**：
```
将原有的 group_partner_approve 组成员
添加到 group_partner_stage_manager 组
```

## 常见问题

### Q1：升级后原有的 state 字段会怎样？
**A**：Odoo 不会自动删除字段，数据会保留。但新模块使用 `stage_id` 和关联的 `state` 字段。

### Q2：可以同时安装两个模块吗？
**A**：不建议。两个模块都修改 `res.partner` 模型，可能会冲突。

### Q3：升级后发现数据不对怎么办？
**A**：使用备份恢复数据库，重新执行迁移步骤。

### Q4：如何批量更新合作伙伴阶段？
**A**：使用列表视图的批量操作功能：
```
1. 选择多个合作伙伴
2. Action → Set Stage to Active/Draft/Inactive
```

### Q5：升级后业务流程有变化吗？
**A**：核心逻辑相同，但术语变化：
- "Approved" → "Active"
- 使用阶段（Stage）而不是状态（State）

## 回滚方案

如果升级后遇到问题，可以回滚：

```bash
# 1. 恢复数据库备份
psql your_database < backup_before_upgrade.sql

# 2. 重新安装 kian_partner_approve
# 进入 Odoo → 应用 → 搜索并安装

# 3. 卸载 partner_stage
# 进入 Odoo → 应用 → 卸载 Partner Stage
```

## 技术支持

如有问题，请查看：
- `README_PARTNER_VALIDATION_CN.md` - 功能说明
- `BUSINESS_VALIDATION_QUICKSTART_CN.md` - 快速指南
- `CHANGELOG.md` - 更新日志

## 升级检查清单

- [ ] 数据库已备份
- [ ] 记录了现有合作伙伴状态数据
- [ ] 卸载了 kian_partner_approve
- [ ] 安装/升级了 partner_stage
- [ ] 执行了数据迁移脚本
- [ ] 验证了合作伙伴阶段显示正确
- [ ] 测试了销售订单验证
- [ ] 测试了采购订单验证
- [ ] 测试了库存调拨验证
- [ ] 测试了发票/账单验证
- [ ] 测试了 CRM 商机验证
- [ ] 配置了权限组
- [ ] 培训了用户新的操作流程
- [ ] 清理了旧数据（可选）

---

**升级完成后，您将拥有更强大、更灵活的合作伙伴阶段管理系统！**
