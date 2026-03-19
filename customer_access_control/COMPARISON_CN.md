# Customer Access Control vs Kian Customer ACL

## 设计理念对比

### Kian Customer ACL（旧方案）

**理念**：全面控制所有联系人的访问权限

- 所有联系人默认受到权限控制
- 必须为每个用户分配权限组
- 供应商、联系人等也受到影响
- 适合需要严格控制所有联系人访问的场景

### Customer Access Control（新方案）

**理念**：选择性控制，灵活管理

- 联系人默认对所有人可见（Odoo 原生行为）
- 只对需要保密的联系人启用访问控制
- 不需要为用户配置权限组
- 供应商、联系人等不受影响
- 适合大多数实际业务场景

## 功能对比表

| 功能特性 | Kian Customer ACL | Customer Access Control |
|---------|-------------------|------------------------|
| **权限组配置** | ✅ 必须为所有用户配置 | ❌ 不需要（可选） |
| **默认行为** | 🔒 限制所有联系人 | 🔓 所有联系人可见 |
| **选择性控制** | ❌ 不支持 | ✅ 支持 |
| **供应商访问** | ⚠️ 受影响 | ✅ 不受影响 |
| **多销售团队** | ✅ 支持 | ✅ 支持 |
| **创建人权限** | ❌ 需要配置 | ✅ 自动拥有 |
| **全局规则** | ❌ 不使用 | ✅ 使用 |
| **学习成本** | 中等 | 低 |
| **配置复杂度** | 高 | 低 |
| **灵活性** | 中等 | 高 |
| **适用场景** | 全面控制 | 选择性控制 |

## 详细对比

### 1. 权限组配置

#### Kian Customer ACL
```
必须操作：
1. 为每个用户分配权限组
   - Only Owner Customer
   - Only Team Customer
   - Access All Customer
2. 如果忘记分配，用户可能看到所有客户或看不到任何客户
3. 新用户需要手动配置
```

#### Customer Access Control
```
可选操作：
1. 普通用户：无需配置，自动生效
2. 特权用户：可选配置"Access All Restricted Contacts"
3. 新用户：自动应用规则，无需配置
```

**优势**：Customer Access Control 零配置，开箱即用

### 2. 默认行为

#### Kian Customer ACL
```
创建联系人 → 自动受权限控制 → 需要分配团队或销售员
```
- 如果忘记分配，可能导致访问问题
- 供应商、合作伙伴也受影响
- 需要为所有联系人考虑权限问题

#### Customer Access Control
```
创建联系人 → 默认所有人可见 → 需要时勾选"受限访问"
```
- 保持 Odoo 原生行为
- 供应商、合作伙伴不受影响
- 只需为保密联系人考虑权限

**优势**：Customer Access Control 更符合实际业务需求

### 3. 使用场景对比

#### 场景：创建普通客户

**Kian Customer ACL**：
1. 创建客户
2. 必须考虑权限问题
3. 需要分配销售员或团队
4. 否则可能导致访问问题

**Customer Access Control**：
1. 创建客户
2. 不勾选"Restricted Access"
3. 完成（所有人可见）

#### 场景：创建保密客户

**Kian Customer ACL**：
1. 创建客户
2. 分配给特定销售员或团队
3. 其他用户自动看不到

**Customer Access Control**：
1. 创建客户
2. 勾选"Restricted Access"
3. 选择授权销售团队
4. 其他用户自动看不到

#### 场景：创建供应商

**Kian Customer ACL**：
1. 创建供应商
2. 供应商也受权限控制
3. 需要考虑权限分配
4. 可能导致采购部门看不到供应商

**Customer Access Control**：
1. 创建供应商
2. 不勾选"Restricted Access"
3. 所有人可见（正常）

**优势**：Customer Access Control 不影响供应商等其他联系人

### 4. 跨团队协作

#### Kian Customer ACL
```
Paul 管理多个团队：
1. 将 Paul 添加到多个销售团队 ✅
2. 为 Paul 分配"Only Team Customer"权限组 ✅
3. 创建客户时选择多个团队 ✅
4. Paul 可以访问这些团队的客户 ✅
```

#### Customer Access Control
```
Paul 管理多个团队：
1. 将 Paul 添加到多个销售团队 ✅
2. 创建客户时勾选"Restricted Access" ✅
3. 选择多个团队 ✅
4. Paul 可以访问这些团队的客户 ✅
```

**优势**：Customer Access Control 少一步配置（不需要分配权限组）

### 5. 权限规则对比

#### Kian Customer ACL

**规则类型**：基于权限组的规则

```xml
<!-- 只对有权限组的用户生效 -->
<record id="rule_partner_team_access" model="ir.rule">
    <field name="groups" eval="[(4, ref('group_customer_team_access'))]"/>
    <field name="domain_force">['|', ('user_id', '=', user.id), ...]</field>
</record>
```

**问题**：
- 如果用户没有权限组，规则不生效
- 用户可能看到所有联系人
- 需要确保所有用户都有权限组

#### Customer Access Control

**规则类型**：全局规则

```xml
<!-- 自动应用于所有用户 -->
<record id="rule_partner_restricted_global" model="ir.rule">
    <field name="global" eval="True"/>
    <field name="domain_force">[
        '|', ('is_restricted', '=', False),
        '|', ('create_uid', '=', user.id),
             ('team_ids.member_ids', '=', user.id)
    ]</field>
</record>
```

**优势**：
- 自动应用于所有用户
- 不需要配置权限组
- 不会出现"忘记配置"的问题

## 迁移建议

### 从 Kian Customer ACL 迁移到 Customer Access Control

#### 适合迁移的场景

✅ 你的大部分联系人不需要访问控制  
✅ 只有部分重要客户需要保密  
✅ 供应商、合作伙伴等受到了不必要的限制  
✅ 用户经常忘记配置权限组  
✅ 希望简化权限管理

#### 不适合迁移的场景

❌ 需要严格控制所有联系人的访问  
❌ 所有客户都需要权限控制  
❌ 已经有完善的权限组配置流程  
❌ 不希望改变现有的工作流程

#### 迁移步骤

1. **备份数据库**（重要！）
```bash
pg_dump your_database > backup_before_migration.sql
```

2. **安装新模块**
- 不要卸载旧模块
- 先安装 Customer Access Control
- 测试新模块功能

3. **数据迁移**（可选）
```python
# 将旧模块的 team_id 迁移到新模块的 team_ids
# 并为所有客户启用受限访问
partners = env['res.partner'].search([('team_id', '!=', False)])
for partner in partners:
    partner.write({
        'is_restricted': True,
        'team_ids': [(4, partner.team_id.id)]
    })
```

4. **测试验证**
- 测试普通用户的访问权限
- 测试跨团队用户的访问权限
- 测试供应商的访问

5. **卸载旧模块**（确认无误后）
- 卸载 Kian Customer ACL
- 清理旧的权限组配置

## 选择建议

### 选择 Kian Customer ACL 如果：

- ✅ 需要严格控制所有联系人的访问
- ✅ 所有客户都需要权限控制
- ✅ 有专门的管理员负责权限配置
- ✅ 用户已经熟悉现有流程

### 选择 Customer Access Control 如果：

- ✅ 只需要控制部分重要客户
- ✅ 希望简化权限管理
- ✅ 不想影响供应商、联系人等
- ✅ 希望零配置、开箱即用
- ✅ 用户经常忘记配置权限组
- ✅ 需要更灵活的权限控制

## 总结

| 方案 | 适用场景 | 优势 | 劣势 |
|-----|---------|------|------|
| **Kian Customer ACL** | 全面控制 | 严格、统一 | 复杂、影响广 |
| **Customer Access Control** | 选择性控制 | 简单、灵活 | 需要手动标记 |

**推荐**：对于大多数企业，**Customer Access Control** 是更好的选择，因为：
1. 更符合实际业务需求
2. 更简单易用
3. 不影响其他类型的联系人
4. 零配置，开箱即用
5. 更灵活的权限控制

如果你需要严格控制所有联系人的访问，可以继续使用 **Kian Customer ACL**。
