# Partner Stage 模块安装指南

## 快速安装

### 1. 更新应用列表
```
Odoo → 应用 → 更新应用列表
```

### 2. 搜索并安装
```
搜索: "Partner Stage"
点击: "安装" 或 "升级"
```

### 3. 验证安装
安装完成后，检查：
- 联系人列表中是否显示 "Stage" 字段
- 是否有三个默认阶段：Draft, Active, Inactive

## 模块信息

- **模块名称**: Partner Stage
- **技术名称**: partner_stage
- **版本**: 18.0.1.1.0
- **类别**: Sales/CRM
- **作者**: Open Source Integrators, OCA
- **许可证**: AGPL-3

## 依赖模块

本模块依赖以下模块（会自动安装）：

- ✅ contacts (联系人)
- ✅ sale (销售)
- ✅ purchase (采购)
- ✅ stock (库存)
- ✅ account (会计)
- ✅ crm (客户关系管理)

## 功能特性

### 核心功能
- ✅ 合作伙伴生命周期阶段管理
- ✅ 三个默认阶段：Draft, Active, Inactive
- ✅ 可自定义阶段
- ✅ 颜色标识
- ✅ 看板视图
- ✅ 批量操作

### 业务验证（新增）
- ✅ 销售订单确认验证
- ✅ 采购订单确认验证
- ✅ 库存调拨验证
- ✅ 发票/账单过账验证
- ✅ CRM 商机赢单验证

## 安装后配置

### 1. 配置权限
```
设置 → 用户与公司 → 用户
选择用户 → 编辑
在 "Partner Stage" 部分:
  - Partner Stage Manager: 可以更改合作伙伴阶段
```

### 2. 配置阶段（可选）
```
联系人 → 配置 → Partner Stages
可以添加、编辑或删除阶段
```

### 3. 设置默认阶段（可选）
```
编辑阶段 → 勾选 "Is Default"
新创建的合作伙伴将使用此阶段
```

## 初始数据设置

### 默认阶段
安装后会自动创建三个阶段：

| 阶段 | 状态 | 颜色 | 序号 | 默认 |
|------|------|------|------|------|
| Draft | draft | 蓝色 | 10 | ✓ |
| Active | confirmed | 绿色 | 20 | ✗ |
| Inactive | cancel | 灰色 | 30 | ✗ |

### 现有合作伙伴
- 安装时，所有现有合作伙伴会自动设为 **Draft** 阶段
- 建议安装后批量审核并设置为 Active

## 批量设置现有合作伙伴

### 方法 1: 使用界面批量操作
```
1. 联系人 → 联系人
2. 选择所有需要激活的合作伙伴
3. Action → Set Stage to Active
```

### 方法 2: 使用 SQL（快速）
```sql
-- 将所有合作伙伴设为 Active
UPDATE res_partner
SET stage_id = (SELECT id FROM res_partner_stage WHERE state = 'confirmed' LIMIT 1)
WHERE active = true;
```

## 从 kian_partner_approve 升级

如果您之前使用 `kian_partner_approve` 模块：

### 升级步骤
1. **备份数据库**
2. **卸载** kian_partner_approve
3. **安装** partner_stage
4. **运行迁移脚本**:
   ```bash
   python migrate_partner_approve_to_stage.py
   ```

详细说明请参考: `UPGRADE_FROM_KIAN_PARTNER_APPROVE_CN.md`

## 验证安装

### 1. 检查阶段显示
```
联系人 → 联系人
应该看到每个合作伙伴都有一个彩色的阶段徽章
```

### 2. 测试业务验证
```
1. 创建一个 Draft 阶段的测试客户
2. 创建销售订单
3. 尝试确认 → 应该报错
4. 将客户设为 Active
5. 再次确认 → 应该成功
```

### 3. 测试权限
```
1. 使用普通用户登录
2. 尝试更改合作伙伴阶段 → 应该无法更改
3. 使用 Partner Stage Manager 用户
4. 尝试更改合作伙伴阶段 → 应该成功
```

## 卸载说明

### 卸载前注意
- 卸载会删除所有阶段数据
- 建议先导出合作伙伴阶段信息
- 确保没有其他模块依赖此模块

### 卸载步骤
```
1. Odoo → 应用
2. 搜索 "Partner Stage"
3. 点击 "卸载"
4. 确认卸载
```

### 卸载后清理（可选）
```sql
-- 删除 stage_id 字段数据
UPDATE res_partner SET stage_id = NULL;

-- 删除阶段表（Odoo 不会自动删除）
DROP TABLE IF EXISTS res_partner_stage CASCADE;
```

## 常见问题

### Q1: 安装后看不到阶段字段？
**A**: 刷新浏览器页面（Ctrl+F5）或清除缓存。

### Q2: 所有合作伙伴都是 Draft 阶段？
**A**: 这是正常的。安装后需要手动或批量设置为 Active。

### Q3: 无法更改阶段？
**A**: 检查用户是否有 "Partner Stage Manager" 权限。

### Q4: 确认订单时报错？
**A**: 确保合作伙伴阶段为 Active。

### Q5: 如何禁用业务验证？
**A**: 目前不支持配置禁用。如需禁用，需要修改代码或卸载模块。

## 性能影响

- **数据库**: 添加 1 个新表（res_partner_stage）和 1 个字段（stage_id）
- **查询性能**: 使用索引字段，影响极小
- **界面性能**: 无明显影响
- **业务流程**: 仅在确认操作时验证，不影响日常操作

## 技术支持

### 文档资源
- `README_PARTNER_VALIDATION_CN.md` - 功能说明
- `BUSINESS_VALIDATION_QUICKSTART_CN.md` - 快速指南
- `UPGRADE_FROM_KIAN_PARTNER_APPROVE_CN.md` - 升级指南
- `CHANGELOG.md` - 更新日志

### 测试工具
- `test_partner_stage_validation.py` - 功能测试
- `migrate_partner_approve_to_stage.py` - 数据迁移

### 获取帮助
1. 查看相关文档
2. 运行测试脚本
3. 检查 Odoo 日志
4. 联系技术支持

## 更新日志

### 18.0.1.1.0 (2025-11-27)
- ✨ 添加业务单据确认验证功能
- ✨ 支持销售订单、采购订单、库存、发票、CRM
- 📝 添加完整的中文文档
- 🔧 添加数据迁移工具

### 18.0.1.0.9 (2025-11-27)
- 🐛 修复批量操作后状态同步问题
- 🐛 修复批量操作返回值错误

### 18.0.1.0.8 (2025-11-27)
- 🔒 添加权限控制
- ✨ 添加批量操作功能

---

**安装完成后，请参考 `BUSINESS_VALIDATION_QUICKSTART_CN.md` 了解如何使用！**
