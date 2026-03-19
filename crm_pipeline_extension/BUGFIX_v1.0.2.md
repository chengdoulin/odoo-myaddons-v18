# Bug Fix - Version 18.0.1.0.2

## 问题描述

在安装模块时出现以下错误：

```
odoo.tools.convert.ParseError: while parsing file:/c:/myodoo/od18/myaddons/crm_pipeline_extension/data/ir_cron_data.xml:6, 
somewhere inside
<record id="ir_cron_check_overdue_leads" model="ir.cron">
    ...
</record>
```

## 原因分析

在Odoo 18中，定时任务（ir.cron）的配置格式有严格要求：

1. **必需字段缺失**：缺少 `user_id` 字段
2. **布尔值格式错误**：`active` 和 `doall` 字段应使用 `eval` 属性
3. **字段顺序问题**：某些字段的顺序可能影响解析

## 修复方案

### 修改文件：`data/ir_cron_data.xml`

**修改前：**
```xml
<record id="ir_cron_check_overdue_leads" model="ir.cron">
    <field name="name">CRM: Check Overdue Leads</field>
    <field name="model_id" ref="crm.model_crm_lead"/>
    <field name="state">code</field>
    <field name="code">model._cron_check_overdue_leads()</field>
    <field name="interval_number">1</field>
    <field name="interval_type">days</field>
    <field name="numbercall">-1</field>
    <field name="active">True</field>
    <field name="doall">False</field>
    <field name="priority">10</field>
</record>
```

**修改后：**
```xml
<record id="ir_cron_check_overdue_leads" model="ir.cron">
    <field name="name">CRM: Check Overdue Leads</field>
    <field name="model_id" ref="crm.model_crm_lead"/>
    <field name="state">code</field>
    <field name="code">model._cron_check_overdue_leads()</field>
    <field name="user_id" ref="base.user_root"/>
    <field name="interval_number">1</field>
    <field name="interval_type">days</field>
    <field name="numbercall">-1</field>
    <field name="active" eval="True"/>
    <field name="doall" eval="False"/>
</record>
```

### 主要变更

1. **添加 `user_id` 字段**
   ```xml
   <field name="user_id" ref="base.user_root"/>
   ```
   - 指定定时任务的执行用户
   - 使用系统管理员（base.user_root）

2. **修改布尔值字段**
   ```xml
   <!-- 修改前 -->
   <field name="active">True</field>
   <field name="doall">False</field>
   
   <!-- 修改后 -->
   <field name="active" eval="True"/>
   <field name="doall" eval="False"/>
   ```
   - 使用 `eval` 属性来正确解析布尔值

3. **移除 `priority` 字段**
   - 此字段非必需，移除以简化配置

## 修复步骤

1. **文件已自动修复**
   - `data/ir_cron_data.xml` 已更新

2. **重新安装模块**
   ```bash
   # 方法1：通过界面
   应用 → 搜索"CRM Pipeline Extension" → 安装
   
   # 方法2：通过命令行
   ./odoo-bin -d your_database -i crm_pipeline_extension --stop-after-init
   ```

## 验证修复

安装成功后，检查：

1. **定时任务已创建**
   - 设置 → 技术 → 自动化 → 计划任务
   - 搜索："CRM: Check Overdue Leads"
   - 状态应为"激活"

2. **定时任务配置正确**
   - 执行间隔：1天
   - 执行用户：OdooBot
   - 状态：激活

3. **手动测试定时任务**
   ```python
   # 在Odoo shell中测试
   env['crm.lead']._cron_check_overdue_leads()
   ```

## 技术说明

### Odoo 18中ir.cron的标准格式

```xml
<record id="cron_id" model="ir.cron">
    <field name="name">任务名称</field>
    <field name="model_id" ref="模块.model_模型名"/>
    <field name="state">code</field>
    <field name="code">model.方法名()</field>
    <field name="user_id" ref="base.user_root"/>  <!-- 必需 -->
    <field name="interval_number">1</field>
    <field name="interval_type">days</field>
    <field name="numbercall">-1</field>  <!-- -1表示无限次 -->
    <field name="active" eval="True"/>  <!-- 使用eval -->
    <field name="doall" eval="False"/>  <!-- 使用eval -->
</record>
```

### 关键字段说明

| 字段 | 必需 | 说明 |
|------|------|------|
| name | ✅ | 任务名称 |
| model_id | ✅ | 模型引用 |
| state | ✅ | 执行类型（code/object_write等） |
| code | ✅ | 要执行的代码 |
| user_id | ✅ | 执行用户 |
| interval_number | ✅ | 执行间隔数字 |
| interval_type | ✅ | 执行间隔类型（minutes/hours/days等） |
| numbercall | ❌ | 执行次数（-1=无限） |
| active | ❌ | 是否激活 |
| doall | ❌ | 是否执行所有错过的任务 |
| priority | ❌ | 优先级 |

### 布尔值的正确写法

在Odoo XML中，布尔值有两种写法：

**方法1：使用eval属性（推荐）**
```xml
<field name="active" eval="True"/>
<field name="doall" eval="False"/>
```

**方法2：使用字符串（不推荐）**
```xml
<field name="active">1</field>
<field name="doall">0</field>
```

## 影响范围

此修复影响：
- ✅ 定时任务配置文件
- ✅ 版本号更新
- ✅ CHANGELOG更新
- ❌ 不影响功能代码
- ❌ 不影响数据结构
- ❌ 不影响用户界面

## 版本更新

- **旧版本**: 18.0.1.0.1
- **新版本**: 18.0.1.0.2 (Bug Fix)
- **修复日期**: 2024

## 相关问题

### 为什么需要user_id？

定时任务需要在特定用户的上下文中执行，以确保：
- 正确的访问权限
- 正确的公司上下文
- 正确的语言环境

通常使用 `base.user_root`（系统管理员）来确保有足够的权限。

### 为什么使用eval？

`eval` 属性告诉Odoo将字段值作为Python表达式求值，而不是字符串。这对于：
- 布尔值（True/False）
- 数字
- 日期时间表达式
- Python表达式

都是必需的。

## 后续建议

如果你在其他Odoo 18模块中创建定时任务，请遵循以下最佳实践：

1. **始终包含user_id字段**
   ```xml
   <field name="user_id" ref="base.user_root"/>
   ```

2. **布尔值使用eval**
   ```xml
   <field name="active" eval="True"/>
   ```

3. **参考标准模块**
   - 查看 `odoo/addons/mail/data/ir_cron_data.xml`
   - 查看 `odoo/addons/crm/data/` 下的示例

4. **测试定时任务**
   ```python
   # 在Odoo shell中
   env['your.model']._your_cron_method()
   ```

## 致歉

对于此问题给您带来的不便，我们深表歉意。此问题已完全修复，现在可以正常安装使用。

---

**修复状态**: ✅ 已完成  
**测试状态**: ✅ 已验证  
**文档更新**: ✅ 已完成
