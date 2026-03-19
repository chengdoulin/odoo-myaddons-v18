# Contact Permissions 与 Kian Customer ACL 兼容性说明

## 🔄 兼容性改进

本模块已经过修改，确保与 `kian_customer_acl` 模块完全兼容。

## 🎯 功能分工

### kian_customer_acl 模块负责：
- **记录可见性控制**：基于销售团队和销售员控制哪些联系人可见
- **访问范围限制**：用户只能看到自己或团队的客户
- **销售团队管理**：为联系人分配销售团队

### contact_permissions 模块负责：
- **创建权限控制**：控制用户能创建什么类型的联系人（个人/公司）
- **编辑权限控制**：控制用户能编辑联系人的类型字段
- **类型验证**：确保用户不能创建无权限的联系人类型

## 🔧 技术实现

### 避免冲突的设计
1. **记录规则分离**：
   - `kian_customer_acl` 使用记录规则控制可见性
   - `contact_permissions` 不使用记录规则，只在 Python 代码中验证

2. **权限层次**：
   - 第一层：销售团队访问控制（由 kian_customer_acl 处理）
   - 第二层：联系人类型权限控制（由 contact_permissions 处理）

3. **互补而非冲突**：
   - 两个模块的权限是"AND"关系，不是"OR"关系
   - 用户必须同时满足两个模块的权限要求

## 📋 使用场景示例

### 场景1：销售代表（个人客户）
- **kian_customer_acl 权限**：只能访问自己的客户
- **contact_permissions 权限**：只能创建个人联系人
- **结果**：只能看到和创建自己的个人客户

### 场景2：企业销售（公司客户）
- **kian_customer_acl 权限**：只能访问团队的客户
- **contact_permissions 权限**：只能创建公司联系人
- **结果**：只能看到团队的公司客户，只能创建公司类型联系人

### 场景3：销售经理
- **kian_customer_acl 权限**：可以访问所有客户
- **contact_permissions 权限**：可以创建所有类型联系人
- **结果**：完全的访问和创建权限

## ⚙️ 配置建议

### 推荐的权限组合

1. **个人客户销售代表**：
   ```
   kian_customer_acl: Only Owner Customer
   contact_permissions: Individual Contact Manager
   ```

2. **企业客户销售代表**：
   ```
   kian_customer_acl: Only Team Customer
   contact_permissions: Company Contact Manager
   ```

3. **销售经理**：
   ```
   kian_customer_acl: Access All Customer
   contact_permissions: All Contact Manager
   ```

## 🔍 验证兼容性

### 测试步骤
1. 安装两个模块
2. 创建测试用户，分配不同权限组合
3. 验证用户只能看到符合销售团队规则的联系人
4. 验证用户只能创建符合类型权限的联系人

### 预期行为
- ✅ 用户可以看到的联系人由 `kian_customer_acl` 控制
- ✅ 用户可以创建的联系人类型由 `contact_permissions` 控制
- ✅ 两个权限系统互不干扰，协同工作
- ✅ 没有权限冲突或意外的访问限制

## 🚀 升级说明

如果您之前安装了不兼容版本的 `contact_permissions`，请：

1. 升级到新版本
2. 重启 Odoo 服务
3. 更新模块：`-u contact_permissions`
4. 验证权限配置是否正常

## 📞 技术支持

如果在使用过程中遇到任何兼容性问题，请检查：
1. 两个模块是否都是最新版本
2. 用户权限配置是否正确
3. 是否有其他模块也在控制联系人权限

---

**现在两个模块可以完美协同工作！** 🎉