# Partner Stage 快速参考卡片

## 🎯 核心规则
**只有 Active 阶段的合作伙伴才能确认业务单据！**

## 📊 三个阶段

| 阶段 | 颜色 | 可以做 | 不能做 |
|------|------|--------|--------|
| 🔵 Draft | 蓝色 | 保存草稿 | ❌ 确认单据 |
| 🟢 Active | 绿色 | ✅ 所有操作 | - |
| ⚫ Inactive | 灰色 | 查看历史 | ❌ 确认单据 |

## 📋 受影响的单据

| 单据 | 操作 | 要求 |
|------|------|------|
| 销售订单 | 确认 | Active |
| 采购订单 | 确认 | Active |
| 库存调拨 | 验证 | Active |
| 发票/账单 | 过账 | Active |
| CRM 商机 | 赢单 | Active |

## 🔧 快速操作

### 单个操作
```
表单视图 → 点击阶段按钮
- Set to Draft
- Set to Active
- Set to Inactive
```

### 批量操作
```
列表视图 → 选择多个 → Action
- Set Stage to Draft
- Set Stage to Active
- Set Stage to Inactive
```

## ⚠️ 常见错误

### 错误提示
```
"The customer 'XXX' must be in 'Active' stage to confirm..."
```

### 解决方法
```
1. 找到合作伙伴 XXX
2. 将其设为 Active 阶段
3. 重新确认单据
```

## 🔐 权限要求

**Partner Stage Manager** 权限才能：
- 更改合作伙伴阶段
- 使用批量操作

## 📚 详细文档

- **快速指南**: `BUSINESS_VALIDATION_QUICKSTART_CN.md`
- **完整说明**: `README_PARTNER_VALIDATION_CN.md`
- **安装指南**: `INSTALLATION_CN.md`
- **升级指南**: `UPGRADE_FROM_KIAN_PARTNER_APPROVE_CN.md`

## 🆘 获取帮助

1. 查看错误提示中的合作伙伴名称
2. 检查该合作伙伴的阶段
3. 确认是否有权限更改阶段
4. 查看详细文档

---

**版本**: 18.0.1.1.0 | **日期**: 2025-11-27
