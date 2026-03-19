# Export Access Control

## 模块概述

Export Access Control 是一个 Odoo 18 模块，用于实现基于模型和用户组的细粒度导出权限控制以及审计日志记录功能。该模块依赖于 OCA 的 `base_export_manager` 模块，扩展了其功能，允许管理员按模型和组设置导出权限，并记录所有导出操作的审计日志。

## 功能特性

1. **按模型和组的导出权限控制**：可以为每个模型和用户组设置是否允许导出
2. **审计日志记录**：自动记录所有导出操作，包括用户、模型、记录数量、导出格式等信息
3. **灵活的权限管理**：可以根据业务需求灵活设置不同模型和组的导出权限
4. **易于使用**：提供了直观的界面，方便管理员设置和查看
5. **与 base_export_manager 模块兼容**：依赖于 base_export_manager 模块，扩展了其功能

## 依赖关系

- **base_export_manager**：OCA 模块，提供了基本的导出权限控制功能
- **web**：Odoo 核心模块，提供了 Web 界面支持

## 安装方法

1. 将模块目录 `export_access_control` 复制到 Odoo 的 addons 目录中
2. 在 Odoo 中安装 `base_export_manager` 模块（如果尚未安装）
3. 在 Odoo 中安装 `export_access_control` 模块

## 使用方法

### 1. 设置导出权限

1. 进入 **设置** -> **技术** -> **Export Access Control** -> **Export Access Controls**
2. 点击 **创建** 按钮，创建一个新的导出访问控制规则
3. 选择 **模型**（如"联系人"、"销售订单"等）
4. 选择 **组**（如"销售经理"、"采购经理"等）
5. 设置 **Allow Export**（是否允许导出）
6. 设置 **Require Audit**（是否需要审计）
7. 点击 **保存** 按钮

### 2. 查看审计日志

1. 进入 **设置** -> **技术** -> **Export Access Control** -> **Export Audit Logs**
2. 查看所有导出操作的审计日志
3. 可以使用搜索和过滤功能查找特定的导出记录

### 3. 从模型视图直接设置

1. 进入 **设置** -> **技术** -> **数据库结构** -> **模型**
2. 打开要设置导出权限的模型（如"联系人"、"销售订单"等）
3. 点击 **Export Access Control** 按钮
4. 在弹出的窗口中设置导出权限

## 技术实现

### 核心模型

1. **`export.access.control`**：用于定义按模型和组的导出权限
   - 字段：`model_id`（模型）、`group_id`（组）、`allow_export`（允许导出）、`require_audit`（需要审计）
   - 每个模型和组的组合只能有一条记录

2. **`export.audit.log`**：用于记录导出操作的审计日志
   - 字段：`user_id`（用户）、`model_id`（模型）、`export_date`（导出日期）、`record_count`（记录数量）、`export_format`（导出格式）、`description`（描述）

### 扩展模型

1. **`ir.model`**：添加了 `export_access_control_ids` 字段，用于关联导出访问控制记录
2. **`res.users`**：
   - 重写了 `fetch_export_models` 方法，实现了基于模型和组的导出权限控制
   - 添加了 `log_export_audit` 方法，用于记录导出审计日志

### 控制器扩展

- **`export.py`**：扩展了 Odoo 的导出功能，实现了自动记录所有导出操作的审计日志
  - 拦截了 CSV 和 Excel 导出操作
  - 记录导出的用户、模型、记录数量、导出格式等信息
  - 支持从 Web 界面导出的审计日志记录

### 视图设计

1. **菜单结构**：
   - 主菜单：**设置** -> **技术** -> **Export Access Control**
   - 子菜单：**Export Access Controls**、**Export Audit Logs**

2. **模型视图**：
   - `export.access.control`：树状视图和表单视图，支持按模型和组设置导出权限
   - `export.audit.log`：树状视图和表单视图，用于查看导出审计日志
   - 扩展了 `ir.model` 的表单视图，添加了 "Export Access Control" 按钮和页面

## 升级指南

### 从早期版本升级

1. 备份数据库
2. 卸载旧版本的模块
3. 安装新版本的模块
4. 运行数据库升级脚本（如果有）

### 升级注意事项

1. 确保备份了所有重要数据
2. 确保所有依赖模块都已升级到兼容版本
3. 测试模块功能，确保所有功能正常工作

## 许可证

该模块采用 AGPL-3.0 许可证，详情请见 LICENSE 文件。

## 作者

- **sander lin**：模块开发和维护
- **Kian Technology**：公司支持

## 联系方式

- 网站：https://www.kian.com.cn
- 邮箱：contact@kian.com.cn

## 贡献

欢迎提交问题报告和功能请求，或者直接提交代码贡献。

## 版本历史

- **18.0.1.0.3**：隐藏 vCard 下载功能，防止用户批量导出联系人信息
  - 技术方案：在 `export_access_control_views.xml` 中通过继承 `web.download_contact`（`ir.actions.server`）并将其 `binding_model_id` 设为 `False`，解除该 server action 与 `res.partner` 模型的绑定，使其不再出现在"操作"菜单中
  - 注意：未删除该 action 本身，仅解除绑定，便于日后恢复

- **18.0.1.0.2**：导出权限控制及审计日志功能迭代更新

- **18.0.1.0.0**：初始版本，实现了基本的导出权限控制和审计日志记录功能

## 技术支持

如需技术支持，请联系我们的技术支持团队。
