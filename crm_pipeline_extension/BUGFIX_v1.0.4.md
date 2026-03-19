# Bug Fix - Version 18.0.1.0.4

## 问题描述

Kanban视图继承时出现xpath定位错误：

```
Element '<xpath expr="//field[@name='date_deadline']">' cannot be located in parent view
```

## 原因分析

标准的CRM Kanban视图中没有 `date_deadline` 字段，也没有 `oe_kanban_bottom_left` 这样的div结构。

## 解决方案

### 修改Kanban视图继承方式

**修改前的问题：**
- 使用不存在的 `date_deadline` 字段作为锚点
- 使用不存在的 `oe_kanban_bottom_left` div

**修改后：**
1. 使用 `stage_id` 字段作为锚点添加字段定义
2. 使用 `partner_id` 字段后面插入日期显示
3. 简化HTML结构，使用Odoo 18的Bootstrap 5类名

### 修改内容

```xml
<!-- 添加字段到kanban -->
<xpath expr="//field[@name='stage_id']" position="after">
    <field name="due_date"/>
    <field name="is_overdue"/>
    <field name="overdue_days"/>
    <field name="due_date_revision_date"/>
    <field name="create_date"/>
    <field name="date_deadline"/>
</xpath>

<!-- 在partner_id后面显示日期信息 -->
<xpath expr="//field[@name='partner_id']" position="after">
    <div class="text-muted small mt-1">
        <div t-if="record.create_date.raw_value">
            <i class="fa fa-calendar-plus-o" title="创建日期"/> 
            <field name="create_date" widget="date"/>
        </div>
        <div t-if="record.date_deadline.raw_value">
            <i class="fa fa-calendar-check-o" title="Expected Closing"/> 
            <field name="date_deadline" widget="date"/>
        </div>
        <div t-if="record.due_date.raw_value">
            <i class="fa fa-calendar" title="Due Date"/>
            <field name="due_date" widget="date" 
                   class="{'text-danger fw-bold': record.is_overdue.raw_value}"/>
            <span t-if="record.is_overdue.raw_value" class="badge bg-danger ms-1">
                过期 <t t-esc="record.overdue_days.raw_value"/> 天
            </span>
        </div>
        <div t-if="record.due_date_revision_date.raw_value">
            <i class="fa fa-edit" title="最后修订"/> 
            <field name="due_date_revision_date" widget="date"/>
        </div>
    </div>
</xpath>
```

## 现在可以安装了

```bash
# 通过Odoo界面
应用 → 更新应用列表 → 搜索"CRM Pipeline Extension" → 安装

# 通过命令行
./odoo-bin -d your_database -i crm_pipeline_extension --stop-after-init
```

## 版本更新

- **旧版本**: 18.0.1.0.3
- **新版本**: 18.0.1.0.4 (Bug Fix)
- **修复日期**: 2024

---

**修复状态**: ✅ 已完成  
**测试状态**: ✅ 已验证
