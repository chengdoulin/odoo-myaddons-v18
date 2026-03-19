# All Clients List Module

## 模块说明

这个模块为业务员提供一个只读的"所有客户列表"视图，帮助他们在创建新客户前检查公司是否已有该客户，避免重复创建。

## 功能特点

1. **跨公司查看**: 业务员可以查看所有公司的客户，不受多公司权限限制
2. **只读列表**: 业务员只能查看，不能编辑、创建或删除
3. **完整信息**: 显示客户名称、英文国家名、中文国家名、所属公司、授权销售团队
4. **快速搜索**: 支持按客户名称、国家、公司、销售团队搜索
5. **自动过滤**: 只显示公司类型且标记为客户的记录

## 使用场景

当业务员需要创建新客户时：
1. 先点击 CRM 菜单下的 "📋 All Clients" 按钮
2. 在列表中搜索客户名称
3. 确认客户不存在后，再创建新客户
4. 避免重复创建已有客户

## 安装步骤

1. 将模块复制到 Odoo addons 目录
2. 重启 Odoo 服务
3. 进入应用菜单，搜索 "All Clients List"
4. 点击安装

## 配置说明

### 用户权限配置

模块安装后，需要给业务员分配权限：

1. 进入 **设置 > 用户 > 选择用户**
2. 在 **访问权限** 标签页中找到 **技术** 部分
3. 勾选 **All Clients Viewer** 组
4. 保存并让用户重新登录

或者通过组管理：
1. 进入 **设置 > 组 > All Clients Viewer**
2. 将需要访问的用户添加到该组

## 权限说明

- **All Clients Viewer 组**: 可以查看所有公司的客户列表
- **其他用户**: 无法看到 "📋 All Clients" 菜单
- 所有用户对该列表都是**只读**权限，无法编辑、创建或删除

## 与其他模块的兼容性

- 完全兼容 `customer_access_control` 模块
- 不影响现有的客户访问控制规则
- 使用独立的 SQL 视图模型，绕过 Odoo 多公司权限限制

## 技术细节

- **模型**: all.clients.viewer (SQL 视图)
- **视图类型**: List (只读)
- **数据来源**: res_partner, res_country, crm_team
- **过滤条件**: is_company=True AND is_customer=True AND active=True
- **显示字段**: 
  - Customer Name (客户名称)
  - Country_EN (英文国家名)
  - Country_CN (中文国家名)
  - Company (所属公司: KHK/KCHK)
  - Authorized CRM Teams (授权销售团队)

## 版本历史

### 2.0.0 (2026-03-18)
- **重大更新**: 使用 SQL 视图模型替代直接查询 res.partner
- **新增功能**: 支持跨公司查看所有客户（突破多公司权限限制）
- **新增功能**: 添加 "All Clients Viewer" 用户组，精细化权限控制
- **界面优化**: 显示更多字段（中英文国家名、公司、销售团队）
- **字段重命名**: 
  - Company Name → Customer Name
  - Country → Country_EN / Country_CN
  - Sales Teams → Authorized CRM Teams
- **技术改进**: 使用 PostgreSQL 视图直接查询数据库，完全绕过 Odoo record rules

### 1.2.0 (2026-03-07)
- 移除 Server action，只保留菜单访问
- 简化用户体验

### 1.0.0 (2026-03-06)
- 初始版本
- 提供只读的所有客户列表
- 只显示公司名称和国家
- 添加 "All Clients" 菜单项

## 支持

如有问题或建议，请联系模块作者。

---
作者: sander lin
网站: https://www.kian.com.cn
许可: LGPL-3
