# Partner Stage 模块更新日志 - 2025年12月14日

## 版本更新
- **版本号**: 18.0.1.6.5 → 18.0.1.6.6
- **更新日期**: 2025年12月14日

## 🐛 重要Bug修复

### Company Contact Only 功能修复

**问题描述**:
- 所有用户都只能创建公司类型的联系人，即使没有勾选 "Company Contact Only" 权限
- 管理员和普通用户都看不到"个人"联系人选项
- 功能行为与预期不符

**修复内容**:

#### 1. 权限检查逻辑修复 (`models/res_partner.py`)
- **修复前**: 当联系人类型未明确指定时，错误地默认设置为公司类型
- **修复后**: 正确处理默认值，只对明确设置为 "Company Contact Only" 的用户进行限制

```python
# 修复前的错误逻辑
elif is_company is None:
    is_company = True  # 强制设置为公司类型

# 修复后的正确逻辑  
elif is_company is None:
    try:
        defaults = self.default_get(['is_company'])
        is_company = defaults.get('is_company', False)
    except Exception:
        is_company = False
```

#### 2. UI显示控制优化 (`views/res_partner_company_only_views.xml`)
- **新增**: 计算字段 `user_has_company_only_permission` 用于动态检测用户权限
- **修复**: 使用条件显示来控制 `company_type` 字段的可见性
- **优化**: 只对 Company Contact Only 用户隐藏联系人类型选择

```python
# 新增计算字段
user_has_company_only_permission = fields.Boolean(
    compute="_compute_user_has_company_only_permission"
)

@api.depends_context('uid')
def _compute_user_has_company_only_permission(self):
    user = self.env.user
    is_company_only = user.has_group('partner_stage.group_company_contact_only')
    for partner in self:
        partner.user_has_company_only_permission = is_company_only
```

#### 3. 子联系人验证逻辑优化
- **新增**: 为 Company Contact Only 用户豁免"公司必须有子联系人"的要求
- **原因**: 这类用户无法创建个人类型的子联系人，强制要求不合理

## ✅ 修复后的功能行为

### 普通用户和管理员
- ✅ 可以看到完整的联系人类型选择（个人/公司）
- ✅ 可以创建个人联系人
- ✅ 可以创建公司联系人
- ✅ 不受任何特殊限制

### Company Contact Only 用户
- ✅ 联系人类型选择被隐藏（只能创建公司类型）
- ✅ 显示友好的提示信息
- ✅ 后端权限验证阻止创建个人联系人
- ✅ 豁免公司子联系人要求

### 子联系人创建
- ✅ 所有用户都可以为公司联系人创建个人类型的子联系人
- ✅ 子联系人不受 Company Contact Only 限制

## 🔧 技术实现细节

### 修改的文件
1. `models/res_partner.py`
   - 修复权限检查逻辑
   - 新增计算字段和方法
   - 优化子联系人验证

2. `views/res_partner_company_only_views.xml`
   - 重构视图逻辑
   - 使用条件显示控制UI元素
   - 添加用户友好的提示信息

### 兼容性
- ✅ 保持与现有功能的完全兼容
- ✅ 不影响其他模块的正常使用
- ✅ 遵循 Odoo 最佳实践

## 🧪 测试建议

### 测试场景
1. **普通用户测试**:
   - 登录没有特殊权限的用户
   - 验证可以创建个人和公司联系人

2. **Company Contact Only 用户测试**:
   - 给用户添加 "Company Contact Only" 权限
   - 验证只能创建公司联系人
   - 验证收到适当的权限提示

3. **管理员测试**:
   - 验证管理员不受任何限制
   - 可以创建和管理所有类型的联系人

4. **子联系人测试**:
   - 验证所有用户都可以为公司创建子联系人
   - 验证子联系人可以是个人类型

## 📝 升级说明

### 升级步骤
1. 更新模块文件
2. 重启 Odoo 服务
3. 验证功能正常工作

### 注意事项
- 本次更新为Bug修复，不涉及数据结构变更
- 无需特殊的数据迁移操作
- 建议在生产环境部署前进行充分测试

---

**维护者**: Kiro AI Assistant  
**更新日期**: 2025年12月14日  
**版本**: 18.0.1.6.6