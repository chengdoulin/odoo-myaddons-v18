# Contact Permissions Module

## 模块概述 (Module Overview)

Contact Permissions 模块为 Odoo 联系人管理提供基于角色的权限控制系统。

This module provides role-based permission control for Odoo contact management.

## 功能特性 (Features)

### 🔐 三种权限组 (Three Permission Groups)

1. **个人联系人权限组 (Individual Contact Manager)**
   - 只能创建和管理个人联系人 (is_company=False)
   - Only can create and manage individual contacts (is_company=False)

2. **公司联系人权限组 (Company Contact Manager)**
   - 只能创建和管理公司联系人 (is_company=True)
   - Only can create and manage company contacts (is_company=True)

3. **全部联系人权限组 (All Contact Manager)**
   - 可以创建和管理所有类型的联系人
   - Can create and manage all types of contacts
   - 自动继承前两个组的权限
   - Automatically inherits permissions from both groups

### 🛡️ 权限控制机制 (Permission Control Mechanisms)

#### 1. 记录规则 (Record Rules)
- 基于用户组自动过滤可见的联系人记录
- Automatically filter visible contact records based on user groups

#### 2. 创建验证 (Creation Validation)
- 在创建联系人时验证用户权限
- Validate user permissions when creating contacts
- 防止越权创建不允许的联系人类型
- Prevent unauthorized creation of disallowed contact types

#### 3. 编辑限制 (Edit Restrictions)
- 防止用户修改联系人类型为无权限的类型
- Prevent users from changing contact type to unauthorized types

#### 4. 界面控制 (Interface Controls)
- 基于权限隐藏/显示相关字段和菜单
- Hide/show relevant fields and menus based on permissions

## 安装和配置 (Installation and Configuration)

### 安装步骤 (Installation Steps)

1. **安装模块**
   ```bash
   # 通过Odoo界面或命令行安装
   python odoo/odoo-bin -c config/odoo18cc.conf -i contact_permissions -d DEV
   ```

2. **配置用户权限**
   - 进入 设置 > 用户和公司 > 用户
   - 编辑用户，在"联系人权限"类别下选择相应的权限组
   - Go to Settings > Users & Companies > Users
   - Edit user, select appropriate permission group under "Contact Permissions" category

### 权限组说明 (Permission Group Descriptions)

| 权限组 | 权限范围 | 适用场景 |
|--------|----------|----------|
| Individual Contact Manager | 仅个人联系人 | 客服、销售助理等只需管理个人客户的角色 |
| Company Contact Manager | 仅公司联系人 | 企业客户经理、B2B销售等只管理企业客户的角色 |
| All Contact Manager | 所有联系人 | 管理员、高级销售经理等需要全面权限的角色 |

## 使用方法 (Usage)

### 用户体验 (User Experience)

#### 个人联系人权限组用户 (Individual Contact Manager Users)
- 看到"Individual Contacts"菜单
- 只能创建 is_company=False 的联系人
- 自动过滤显示个人联系人
- 尝试创建公司联系人时会收到权限错误

#### 公司联系人权限组用户 (Company Contact Manager Users)
- 看到"Company Contacts"菜单
- 只能创建 is_company=True 的联系人
- 自动过滤显示公司联系人
- 尝试创建个人联系人时会收到权限错误

#### 全部联系人权限组用户 (All Contact Manager Users)
- 看到"All Contacts"菜单
- 可以创建任何类型的联系人
- 可以看到所有联系人记录
- is_company 字段可编辑

## 技术实现 (Technical Implementation)

### 文件结构 (File Structure)
```
contact_permissions/
├── __init__.py
├── __manifest__.py
├── models/
│   ├── __init__.py
│   └── res_partner.py          # 联系人模型扩展
├── security/
│   ├── contact_security.xml    # 安全组和记录规则
│   └── ir.model.access.csv     # 模型访问权限
└── views/
    └── res_partner_views.xml   # 视图权限控制
```

### 核心功能 (Core Features)

#### 1. 模型验证 (Model Validation)
```python
def _check_contact_type_permissions(self, vals):
    """检查用户是否有权限创建/修改指定类型的联系人"""
```

#### 2. 默认值设置 (Default Value Setting)
```python
def default_get(self, fields_list):
    """根据用户权限设置默认联系人类型"""
```

#### 3. 搜索过滤 (Search Filtering)
```python
def search_read(self, domain=None, ...):
    """基于权限过滤搜索结果"""
```

## 安全特性 (Security Features)

- ✅ 记录级别的访问控制
- ✅ 创建时权限验证
- ✅ 编辑时权限验证
- ✅ 界面元素的条件显示
- ✅ 菜单访问控制
- ✅ 错误消息提示

## 兼容性 (Compatibility)

- **Odoo版本**: 18.0+
- **依赖模块**: base, contacts
- **数据库**: PostgreSQL
- **浏览器**: 现代浏览器 (Chrome, Firefox, Safari, Edge)

## 故障排除 (Troubleshooting)

### 常见问题 (Common Issues)

1. **用户看不到联系人菜单**
   - 检查用户是否被分配到相应的权限组
   - 确保模块已正确安装

2. **用户仍能创建不允许的联系人类型**
   - 检查记录规则是否正确应用
   - 验证安全组配置

3. **权限错误消息**
   - 这是正常的权限控制，用户需要被分配到正确的权限组

## 扩展和定制 (Extension and Customization)

模块设计为可扩展的，可以：
- 添加更多细粒度的权限控制
- 集成其他模块的权限系统
- 自定义权限验证逻辑

## 支持 (Support)

如有问题或需要定制，请联系：
- 作者：sander lin
- 网站：https://www.kian.com