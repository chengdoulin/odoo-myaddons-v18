# 会计科目表导出导入指南

## 概述

这个增强版的 `parent_chart_of_account` 模块现在支持导出和导入完整的会计科目表数据，包括：
- 科目代码和名称
- 科目类型和属性
- 父子层级关系
- 是否明细科目设置
- 其他科目配置

## 使用场景

当你在一个Odoo环境中已经配置好了完整的会计科目表（390多个科目），想要在其他Odoo环境中复制相同的科目结构时，可以使用这个功能。

## 导出步骤

### 方法一：使用导出向导（推荐）

1. 在已配置好科目表的Odoo环境中，进入：
   **会计 > 配置 > Export Chart of Accounts**

2. 选择要导出的公司

3. 点击"导出会计科目"按钮

4. 导出完成后，可以：
   - 下载JSON文件（用于备份和查看）
   - 点击"生成模块数据文件"生成XML数据文件

### 方法二：使用脚本生成（高级用户）

1. 启动Odoo shell：
   ```bash
   python odoo-bin shell -d your_database_name
   ```

2. 在shell中运行：
   ```python
   exec(open('myaddons/parent_chart_of_account/tools/generate_chart_data.py').read())
   ```

3. 脚本会自动生成 `data/chart_of_accounts_data.xml` 文件

## 安装步骤

### 准备模块

1. 将生成的 `chart_of_accounts_data.xml` 文件放置在模块的 `data/` 目录中

2. 确保 `__manifest__.py` 文件中的 `data` 列表包含了这个文件：
   ```python
   'data': [
       'security/ir.model.access.csv',
       'views/account_account_views.xml', 
       'views/chart_export_wizard_views.xml',
       'data/chart_of_accounts_data.xml',  # 这个文件包含你的科目数据
   ],
   ```

### 在目标环境中安装

1. 将整个 `parent_chart_of_account` 模块复制到目标Odoo环境的addons目录

2. 更新模块列表：
   - 进入 **应用** 菜单
   - 点击 **更新应用列表**

3. 安装模块：
   - 搜索 "Parent Chart of Account"
   - 点击 **安装**

4. 模块安装完成后，所有的会计科目将自动创建，包括：
   - 390多个科目的完整结构
   - 正确的父子层级关系
   - 明细科目标记
   - 其他科目属性

## 验证安装

安装完成后，可以通过以下方式验证：

1. 进入 **会计 > 配置 > 会计科目表**

2. 检查科目数量是否正确（应该有390多个科目）

3. 检查父子关系：
   - 查看科目表中的"Parent Account"字段
   - 进入父科目的"Child Accounts"标签页查看子科目

4. 检查明细科目设置：
   - 查看"Is Detailed Account"字段
   - 只有明细科目可以在凭证中使用

## 文件结构

```
parent_chart_of_account/
├── __init__.py
├── __manifest__.py
├── data/
│   └── chart_of_accounts_data.xml      # 会计科目数据文件
├── models/
│   ├── __init__.py
│   └── account_account.py              # 科目模型扩展
├── security/
│   └── ir.model.access.csv             # 权限配置
├── tools/
│   ├── export_chart_data.py            # 完整导出脚本
│   └── generate_chart_data.py          # 简化生成脚本
├── views/
│   ├── account_account_views.xml       # 科目视图
│   └── chart_export_wizard_views.xml   # 导出向导视图
├── wizard/
│   ├── __init__.py
│   └── chart_export_wizard.py          # 导出向导模型
└── CHART_EXPORT_GUIDE.md              # 本指南
```

## 注意事项

1. **数据不重复**：数据文件使用 `noupdate="1"` 标记，确保在模块升级时不会重复创建科目

2. **公司匹配**：导出的科目会应用到安装模块的公司，确保目标环境的公司设置正确

3. **权限要求**：需要会计管理员权限才能使用导出功能

4. **备份建议**：在目标环境安装前，建议先备份数据库

5. **测试环境**：建议先在测试环境中验证导入效果

## 故障排除

### 常见问题

1. **科目重复**：如果目标环境已有同代码的科目，可能会出现冲突
   - 解决：清理目标环境的科目表或修改科目代码

2. **父子关系错误**：如果父科目不存在，子科目的父子关系可能失败
   - 解决：检查数据文件中的XML ID引用是否正确

3. **权限错误**：无法访问导出功能
   - 解决：确保用户具有会计管理员权限

### 日志检查

如果安装过程中出现问题，可以检查Odoo日志：
```bash
tail -f /var/log/odoo/odoo.log
```

## 技术细节

### 数据文件格式

生成的XML数据文件包含两个部分：

1. **科目创建**：创建所有科目记录，但不设置父子关系
2. **关系设置**：在所有科目创建完成后，设置父子关系

这种两阶段方式确保了复杂层级结构的正确创建。

### XML ID命名规则

科目的XML ID基于科目代码生成：
- 原代码：`1001.01`
- XML ID：`account_1001_01`
- 特殊字符会被替换为下划线

## 支持

如果在使用过程中遇到问题，请：

1. 检查本指南的故障排除部分
2. 查看Odoo日志文件
3. 联系模块开发者或Odoo实施顾问

## 版本历史

- **v18.0.1.1.0**：添加导出导入功能
- **v18.0.1.0.1**：基础父子层级功能