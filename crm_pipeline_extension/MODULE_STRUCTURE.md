# CRM Pipeline Extension - 模块结构说明

## 📁 目录结构

```
crm_pipeline_extension/
│
├── __init__.py                          # 模块初始化
├── __manifest__.py                      # 模块清单文件
│
├── models/                              # 模型目录
│   ├── __init__.py
│   ├── crm_lead.py                     # CRM Lead模型扩展
│   └── crm_stage.py                    # CRM Stage模型扩展
│
├── wizard/                              # 向导目录
│   ├── __init__.py
│   ├── crm_lead_lost.py                # Lost原因向导扩展
│   └── crm_lead_lost_views.xml         # Lost向导视图
│
├── views/                               # 视图目录
│   └── crm_lead_views.xml              # CRM Lead视图扩展
│
├── data/                                # 数据目录
│   ├── crm_stage_data.xml              # 阶段数据
│   ├── crm_lost_reason_data.xml        # 丢单原因数据
│   └── ir_cron_data.xml                # 定时任务数据
│
├── security/                            # 安全目录
│   └── ir.model.access.csv             # 访问权限配置
│
├── tests/                               # 测试目录
│   ├── __init__.py
│   └── test_crm_pipeline_extension.py  # 单元测试
│
├── static/                              # 静态资源目录
│   └── description/                     # 模块描述
│       ├── index.html                   # HTML描述页面
│       └── icon.png.txt                 # 图标说明
│
├── README.md                            # 英文说明文档
├── 使用指南.md                          # 中文使用指南
├── DEPLOYMENT_CHECKLIST.md             # 部署检查清单
├── CHANGELOG.md                         # 版本更新日志
├── QUICK_REFERENCE.md                  # 快速参考卡
└── MODULE_STRUCTURE.md                 # 本文件
```

---

## 📄 文件说明

### 核心文件

#### `__manifest__.py`
模块的清单文件，定义：
- 模块名称、版本、分类
- 依赖模块
- 数据文件加载顺序
- 模块描述

#### `__init__.py`
模块初始化文件，导入子模块：
- models
- wizard

---

### Models（模型）

#### `models/crm_lead.py`
扩展CRM Lead模型，添加：

**新增字段：**
- `due_date`: Due Date字段（必填）
- `previous_due_date`: 上一次的Due Date
- `due_date_revision_date`: 修订日期
- `is_overdue`: 是否过期（计算字段）
- `overdue_days`: 过期天数（计算字段）

**新增方法：**
- `_compute_is_overdue()`: 计算过期状态
- `create()`: 重写创建方法，初始化due_date
- `write()`: 重写写入方法，记录变更
- `_check_and_move_to_overdue_stage()`: 检查并移动到过期阶段
- `action_set_lost()`: 重写Lost动作，强制填写原因
- `_cron_check_overdue_leads()`: 定时任务方法

#### `models/crm_stage.py`
扩展CRM Stage模型，添加：

**新增字段：**
- `is_overdue_stage`: 标记是否为过期阶段

---

### Wizard（向导）

#### `wizard/crm_lead_lost.py`
扩展Lost原因向导：

**重写方法：**
- `default_get()`: 设置默认值
- `action_lost_reason_apply()`: 应用丢单原因，移动到Lost阶段

#### `wizard/crm_lead_lost_views.xml`
Lost向导视图扩展：
- 将lost_reason_id设为必填

---

### Views（视图）

#### `views/crm_lead_views.xml`
CRM Lead视图扩展，包括：

**表单视图：**
- 添加Due Date字段
- 添加Due Date变更历史组

**列表视图：**
- 添加Due Date列
- 添加过期状态和天数列

**Kanban视图：**
- 在卡片上显示创建日期
- 显示Expected Closing
- 显示Due Date（过期时红色）
- 显示最后修订日期
- 显示过期徽章

**搜索视图：**
- 添加"已过期"筛选器
- 添加"即将过期"筛选器
- 添加按Due Date分组

---

### Data（数据）

#### `data/crm_stage_data.xml`
创建阶段数据：
- Lost阶段（sequence=90, fold=True）
- DueDate (Overdue)阶段（sequence=85, fold=False）

#### `data/crm_lost_reason_data.xml`
创建默认丢单原因：
- 价格太高
- 选择了竞争对手
- 客户没有预算
- 客户无响应
- 时机不对
- 其他原因

#### `data/ir_cron_data.xml`
创建定时任务：
- 名称：CRM: Check Overdue Leads
- 频率：每天一次
- 功能：检查并更新过期商机

---

### Security（安全）

#### `security/ir.model.access.csv`
访问权限配置：
- Sales Salesman (sales_team.group_sale_salesman)：读、写、创建权限
- Sales Manager (sales_team.group_sale_manager)：完全权限

---

### Tests（测试）

#### `tests/test_crm_pipeline_extension.py`
单元测试套件，包括：
- Due Date必填测试
- Due Date变更跟踪测试
- 过期检测测试
- 自动阶段移动测试
- Lost原因必填测试
- 各种边界情况测试

---

### Static（静态资源）

#### `static/description/index.html`
模块的HTML描述页面，用于：
- 应用商店展示
- 模块详情页面

#### `static/description/icon.png`
模块图标（需自行添加）

---

### Documentation（文档）

#### `README.md`
英文说明文档，包括：
- 模块概述
- 功能特性
- 安装说明
- 使用指南
- 技术说明

#### `使用指南.md`
中文使用指南，包括：
- 快速开始
- 功能详解
- 业务场景示例
- 常见问题
- 最佳实践

#### `DEPLOYMENT_CHECKLIST.md`
部署检查清单，包括：
- 部署前准备
- 安装步骤
- 安装后配置
- 功能测试
- 性能检查
- 用户培训
- 监控和维护
- 回滚计划

#### `CHANGELOG.md`
版本更新日志，记录：
- 新增功能
- 技术细节
- 未来计划

#### `QUICK_REFERENCE.md`
快速参考卡，提供：
- 快速开始指南
- 常用操作
- 配置路径
- 常见问题

---

## 🔄 数据流程

### 1. 创建商机流程
```
用户创建商机
    ↓
检查due_date是否提供
    ↓
否 → 使用date_deadline或默认30天后
    ↓
保存商机
```

### 2. 修改Due Date流程
```
用户修改due_date
    ↓
write()方法拦截
    ↓
记录previous_due_date
    ↓
记录due_date_revision_date
    ↓
保存变更
    ↓
触发_check_and_move_to_overdue_stage()
    ↓
检查是否过期
    ↓
是 → 移动到DueDate阶段
```

### 3. 标记Lost流程
```
用户点击Lost按钮
    ↓
action_set_lost()方法
    ↓
检查是否有lost_reason_id
    ↓
否 → 打开Lost原因向导
    ↓
用户选择原因（必填）
    ↓
提交向导
    ↓
action_lost_reason_apply()
    ↓
标记为Lost
    ↓
移动到Lost阶段
```

### 4. 定时任务流程
```
每天执行定时任务
    ↓
_cron_check_overdue_leads()
    ↓
搜索过期商机
    ↓
排除已Lost或Won的
    ↓
调用_check_and_move_to_overdue_stage()
    ↓
批量更新阶段
```

---

## 🔌 扩展点

### 如何扩展此模块

#### 1. 添加新字段
在`models/crm_lead.py`中添加字段定义

#### 2. 添加新视图
在`views/crm_lead_views.xml`中添加视图继承

#### 3. 添加新阶段
在`data/crm_stage_data.xml`中添加记录

#### 4. 添加新的丢单原因
在`data/crm_lost_reason_data.xml`中添加记录

#### 5. 修改定时任务频率
在`data/ir_cron_data.xml`中修改interval_number和interval_type

#### 6. 添加新的业务逻辑
在`models/crm_lead.py`中添加新方法

---

## 🛠️ 开发指南

### 修改代码后的步骤

1. **更新模块**
   ```bash
   odoo-bin -u crm_pipeline_extension -d your_database
   ```

2. **重启服务**
   ```bash
   sudo systemctl restart odoo
   ```

3. **清除缓存**
   - 清除浏览器缓存
   - 或使用Ctrl+Shift+R强制刷新

### 调试技巧

1. **查看日志**
   ```bash
   tail -f /var/log/odoo/odoo.log
   ```

2. **使用pdb调试**
   ```python
   import pdb; pdb.set_trace()
   ```

3. **使用Odoo shell**
   ```bash
   odoo-bin shell -d your_database
   ```

---

## 📊 数据库结构

### 新增字段（crm_lead表）

| 字段名 | 类型 | 说明 |
|--------|------|------|
| due_date | Date | Due Date（必填） |
| previous_due_date | Date | 上一次的Due Date |
| due_date_revision_date | Datetime | 修订日期 |
| is_overdue | Boolean | 是否过期（计算） |
| overdue_days | Integer | 过期天数（计算） |

### 新增字段（crm_stage表）

| 字段名 | 类型 | 说明 |
|--------|------|------|
| is_overdue_stage | Boolean | 是否为过期阶段 |

---

## 🔐 权限说明

### 访问权限

- **Sales Salesman** (sales_team.group_sale_salesman): 可以查看、创建、修改商机和阶段
- **Sales Manager** (sales_team.group_sale_manager): 拥有完全权限，包括删除

### 数据权限

- 遵循Odoo标准的CRM权限规则
- 用户只能看到自己团队的商机（如果启用了团队规则）

---

## 📝 维护建议

### 定期维护任务

1. **每月**
   - 审查丢单原因使用情况
   - 检查过期商机处理情况
   - 优化阶段配置

2. **每季度**
   - 审查定时任务执行日志
   - 分析Due Date变更趋势
   - 收集用户反馈

3. **每年**
   - 归档历史数据
   - 优化数据库性能
   - 更新文档

---

**版本：** 18.0.1.0.0  
**最后更新：** 2024
