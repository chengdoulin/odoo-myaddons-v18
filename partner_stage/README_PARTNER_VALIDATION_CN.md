# Partner Stage 业务单据验证功能说明

## 概述

本功能扩展了 `partner_stage` 模块，添加了业务单据确认时的合作伙伴阶段验证。只有处于 **Active（激活）** 阶段的合作伙伴才能确认相关业务单据，处于 **Draft（草稿）** 阶段的合作伙伴只能保存单据为草稿状态。

## 功能特性

### 1. 销售订单（Sale Order）
- **限制规则**：只有客户状态为 "Active" 时才能确认销售订单
- **错误提示**：`客户 'XXX' 必须处于 'Active' 阶段才能确认销售订单！`
- **影响方法**：`action_confirm()`

### 2. 采购订单（Purchase Order）
- **限制规则**：只有供应商状态为 "Active" 时才能确认采购订单
- **错误提示**：`供应商 'XXX' 必须处于 'Active' 阶段才能确认采购订单！`
- **影响方法**：`button_confirm()`

### 3. 库存调拨（Stock Picking）
- **限制规则**：只有合作伙伴状态为 "Active" 时才能验证库存调拨
- **错误提示**：`合作伙伴 'XXX' 必须处于 'Active' 阶段才能验证库存调拨！`
- **影响方法**：`button_validate()`

### 4. 发票/账单（Invoice/Bill）
- **限制规则**：只有合作伙伴状态为 "Active" 时才能过账发票或账单
- **错误提示**：
  - 供应商账单：`供应商 'XXX' 必须处于 'Active' 阶段才能过账供应商账单！`
  - 客户发票：`客户 'XXX' 必须处于 'Active' 阶段才能过账发票！`
- **影响方法**：`action_post()`

### 5. CRM 商机（CRM Opportunity）
- **限制规则**：只有客户状态为 "Active" 时才能将商机标记为赢单
- **错误提示**：`客户 'XXX' 必须处于 'Active' 阶段才能将商机标记为赢单！`
- **影响方法**：`action_set_won()`

## 合作伙伴阶段说明

### Draft（草稿）
- **状态值**：`draft`
- **用途**：新创建的合作伙伴默认阶段
- **限制**：不能确认任何业务单据，只能保存为草稿

### Active（激活）
- **状态值**：`confirmed`
- **用途**：已审核通过的合作伙伴
- **权限**：可以确认所有业务单据

### Inactive（停用）
- **状态值**：`cancel`
- **用途**：已停用的合作伙伴
- **限制**：不能确认任何业务单据

## 使用流程

### 1. 创建新合作伙伴
```
新合作伙伴 → 默认阶段：Draft
```

### 2. 审核合作伙伴
```
Draft → 点击 "Set to Active" 按钮 → Active
```
需要 "Partner Stage Manager" 权限

### 3. 创建业务单据
- **Draft 阶段合作伙伴**：可以创建和保存单据为草稿，但不能确认
- **Active 阶段合作伙伴**：可以创建、保存并确认单据

### 4. 停用合作伙伴
```
Active → 点击 "Set to Inactive" 按钮 → Inactive
```
需要 "Partner Stage Manager" 权限

## 技术实现

### 新增文件
```
ocaaddons/partner_stage/models/
├── sale_order.py          # 销售订单验证
├── purchase_order.py      # 采购订单验证
├── stock_picking.py       # 库存调拨验证
├── account_move.py        # 发票/账单验证
└── crm_lead.py           # CRM 商机验证
```

### 依赖模块
```python
"depends": ["contacts", "sale", "purchase", "stock", "account", "crm"]
```

### 验证逻辑
所有验证都在相应的确认方法中进行：
```python
if partner.state != "confirmed":
    raise UserError(_("合作伙伴必须处于 'Active' 阶段..."))
```

## 与原 kian_partner_approve 模块的对比

| 特性 | kian_partner_approve | partner_stage (新) |
|------|---------------------|-------------------|
| 状态字段 | `state` (draft/approved) | `state` (draft/confirmed/cancel) |
| 阶段管理 | 简单两阶段 | 灵活的多阶段系统 |
| 可扩展性 | 固定阶段 | 可自定义阶段 |
| OCA 标准 | 否 | 是 |
| 业务验证 | ✓ | ✓ |

## 升级说明

如果您之前使用 `kian_partner_approve` 模块：

1. **卸载旧模块**：
   ```
   卸载 kian_partner_approve
   ```

2. **安装新模块**：
   ```
   升级 partner_stage 模块
   ```

3. **数据迁移**：
   - `state='approved'` → `stage_id=Active, state='confirmed'`
   - `state='draft'` → `stage_id=Draft, state='draft'`

## 权限要求

- **Partner Stage Manager**：可以更改合作伙伴阶段
- **普通用户**：只能查看合作伙伴阶段，不能修改

## 注意事项

1. 确保在确认业务单据前，合作伙伴已设置为 "Active" 阶段
2. 如果需要临时处理 Draft 阶段的合作伙伴单据，请先将其设置为 Active
3. 停用的合作伙伴（Inactive）同样不能确认业务单据
4. 所有验证都会显示清晰的错误提示，包含合作伙伴名称

## 版本信息

- **模块版本**：18.0.1.1.0
- **Odoo 版本**：18.0
- **更新日期**：2025-11-27
