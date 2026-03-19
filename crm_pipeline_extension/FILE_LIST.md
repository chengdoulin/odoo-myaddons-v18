# CRM Pipeline Extension - 文件清单

## 📁 完整文件列表

### 核心文件（必需）

```
crm_pipeline_extension/
├── __init__.py                          # 模块初始化
├── __manifest__.py                      # 模块清单（必需）
```

### 模型文件（Models）

```
models/
├── __init__.py                          # 模型初始化
├── crm_lead.py                         # CRM Lead扩展（核心）
└── crm_stage.py                        # CRM Stage扩展
```

### 向导文件（Wizard）

```
wizard/
├── __init__.py                          # 向导初始化
├── crm_lead_lost.py                    # Lost原因向导扩展
└── crm_lead_lost_views.xml             # Lost向导视图
```

### 视图文件（Views）

```
views/
└── crm_lead_views.xml                  # CRM Lead视图扩展（核心）
```

### 数据文件（Data）

```
data/
├── crm_stage_data.xml                  # 阶段数据（Lost, DueDate）
├── crm_lost_reason_data.xml            # 丢单原因数据
└── ir_cron_data.xml                    # 定时任务配置
```

### 安全文件（Security）

```
security/
└── ir.model.access.csv                 # 访问权限配置
```

### 测试文件（Tests）

```
tests/
├── __init__.py                          # 测试初始化
└── test_crm_pipeline_extension.py      # 单元测试
```

### 静态资源（Static）

```
static/
└── description/
    ├── index.html                       # HTML描述页面
    └── icon.png.txt                     # 图标说明（需添加icon.png）
```

### 文档文件（Documentation）

```
├── START_HERE.md                        # 快速开始指南 ⭐
├── README.md                            # 英文说明
├── README_CN.md                         # 中文说明
├── 使用指南.md                          # 详细使用指南
├── INSTALLATION.md                      # 安装说明
├── DEPLOYMENT_CHECKLIST.md             # 部署检查清单
├── MODULE_STRUCTURE.md                 # 模块结构说明
├── QUICK_REFERENCE.md                  # 快速参考卡
├── CHANGELOG.md                         # 版本更新日志
├── PROJECT_SUMMARY.md                  # 项目总结
└── FILE_LIST.md                        # 本文件
```

---

## 📊 文件统计

### 按类型统计

| 类型 | 数量 | 说明 |
|------|------|------|
| Python文件 | 7 | 包含__init__.py |
| XML文件 | 4 | 视图和数据 |
| CSV文件 | 1 | 权限配置 |
| Markdown文档 | 11 | 各类文档 |
| HTML文件 | 1 | 模块描述 |
| 文本文件 | 1 | 图标说明 |
| **总计** | **25** | **所有文件** |

### 按目录统计

| 目录 | 文件数 | 说明 |
|------|--------|------|
| 根目录 | 13 | 核心文件+文档 |
| models/ | 3 | 模型文件 |
| wizard/ | 3 | 向导文件 |
| views/ | 1 | 视图文件 |
| data/ | 3 | 数据文件 |
| security/ | 1 | 权限文件 |
| tests/ | 2 | 测试文件 |
| static/description/ | 2 | 静态资源 |
| **总计** | **28** | **包含目录** |

---

## 🔍 文件详细说明

### 1. 核心Python文件

#### `__init__.py`（根目录）
```python
# 导入子模块
from . import models
from . import wizard
```

#### `__manifest__.py`
- 模块元数据
- 依赖声明
- 数据文件加载顺序
- 约60行

#### `models/crm_lead.py`
- CRM Lead模型扩展
- 核心业务逻辑
- 约140行
- **最重要的文件**

#### `models/crm_stage.py`
- CRM Stage模型扩展
- 添加is_overdue_stage字段
- 约15行

#### `wizard/crm_lead_lost.py`
- Lost原因向导扩展
- 强制填写原因逻辑
- 约30行

#### `tests/test_crm_pipeline_extension.py`
- 单元测试套件
- 9个测试用例
- 约150行

---

### 2. XML文件

#### `views/crm_lead_views.xml`
- 表单视图扩展
- 列表视图扩展
- Kanban视图扩展
- 搜索视图扩展
- 约150行
- **最重要的视图文件**

#### `wizard/crm_lead_lost_views.xml`
- Lost向导视图扩展
- 设置lost_reason_id为必填
- 约20行

#### `data/crm_stage_data.xml`
- 创建Lost阶段
- 创建DueDate阶段
- 约30行

#### `data/crm_lost_reason_data.xml`
- 创建6个默认丢单原因
- 约40行

#### `data/ir_cron_data.xml`
- 定时任务配置
- 每天执行一次
- 约20行

---

### 3. 文档文件

#### `START_HERE.md` ⭐
- 快速开始指南
- 新用户必读
- 约150行

#### `README.md`
- 英文说明文档
- 功能介绍
- 约200行

#### `README_CN.md`
- 中文说明文档
- 完整功能说明
- 约300行

#### `使用指南.md`
- 详细使用指南
- 业务场景示例
- 约500行
- **最详细的文档**

#### `INSTALLATION.md`
- 安装说明
- 故障排除
- 约400行

#### `DEPLOYMENT_CHECKLIST.md`
- 部署检查清单
- 测试步骤
- 约350行

#### `MODULE_STRUCTURE.md`
- 模块结构说明
- 技术架构
- 约450行

#### `QUICK_REFERENCE.md`
- 快速参考卡
- 常用操作
- 约200行
- **可打印**

#### `CHANGELOG.md`
- 版本更新日志
- 功能清单
- 约150行

#### `PROJECT_SUMMARY.md`
- 项目总结
- 需求分析
- 约300行

#### `FILE_LIST.md`
- 本文件
- 文件清单
- 约200行

---

## 📦 必需文件 vs 可选文件

### 必需文件（模块运行必需）

```
✅ __init__.py
✅ __manifest__.py
✅ models/__init__.py
✅ models/crm_lead.py
✅ models/crm_stage.py
✅ wizard/__init__.py
✅ wizard/crm_lead_lost.py
✅ wizard/crm_lead_lost_views.xml
✅ views/crm_lead_views.xml
✅ data/crm_stage_data.xml
✅ data/crm_lost_reason_data.xml
✅ data/ir_cron_data.xml
✅ security/ir.model.access.csv
```

**总计：13个文件**

### 可选文件（增强功能）

```
📄 tests/（测试文件）
📄 static/（静态资源）
📄 所有.md文档文件
```

**总计：15个文件**

---

## 🎯 关键文件标记

### ⭐⭐⭐ 核心文件（必须理解）

1. `__manifest__.py` - 模块配置
2. `models/crm_lead.py` - 核心业务逻辑
3. `views/crm_lead_views.xml` - 用户界面

### ⭐⭐ 重要文件（建议理解）

4. `wizard/crm_lead_lost.py` - Lost逻辑
5. `data/crm_stage_data.xml` - 阶段数据
6. `使用指南.md` - 使用说明

### ⭐ 辅助文件（参考使用）

7. `tests/test_crm_pipeline_extension.py` - 测试
8. 其他文档文件

---

## 📝 文件修改频率

### 经常修改
- `models/crm_lead.py` - 业务逻辑调整
- `views/crm_lead_views.xml` - 界面调整
- `data/crm_lost_reason_data.xml` - 丢单原因

### 偶尔修改
- `__manifest__.py` - 版本更新
- `data/ir_cron_data.xml` - 定时任务频率
- 文档文件 - 内容更新

### 很少修改
- `__init__.py` - 初始化
- `security/ir.model.access.csv` - 权限
- `models/crm_stage.py` - 阶段模型

---

## 🔧 开发时的文件依赖

### 依赖关系图

```
__manifest__.py
    ├── models/
    │   ├── __init__.py
    │   ├── crm_lead.py
    │   └── crm_stage.py
    ├── wizard/
    │   ├── __init__.py
    │   ├── crm_lead_lost.py
    │   └── crm_lead_lost_views.xml
    ├── views/
    │   └── crm_lead_views.xml
    ├── data/
    │   ├── crm_stage_data.xml
    │   ├── crm_lost_reason_data.xml
    │   └── ir_cron_data.xml
    └── security/
        └── ir.model.access.csv
```

---

## 📋 文件检查清单

### 安装前检查

- [ ] 所有Python文件存在
- [ ] 所有XML文件存在
- [ ] __manifest__.py配置正确
- [ ] security/ir.model.access.csv存在
- [ ] 文件权限正确（Linux）

### 开发时检查

- [ ] Python文件无语法错误
- [ ] XML文件格式正确
- [ ] 所有__init__.py正确导入
- [ ] 测试文件可运行
- [ ] 文档保持更新

---

## 💾 文件大小估算

| 文件类型 | 总大小 | 说明 |
|----------|--------|------|
| Python文件 | ~15KB | 约500行代码 |
| XML文件 | ~12KB | 约300行 |
| 文档文件 | ~150KB | 约3000行 |
| 其他文件 | ~5KB | CSV, HTML等 |
| **总计** | **~182KB** | **不含图标** |

---

## 🎨 建议添加的文件

### 可选但推荐

1. **icon.png**
   - 256x256像素
   - PNG格式
   - 放在static/description/

2. **LICENSE**
   - LGPL-3许可证文本
   - 放在根目录

3. **.gitignore**
   - 忽略__pycache__
   - 忽略*.pyc

4. **requirements.txt**
   - Python依赖（如有）

---

## 📚 文档阅读顺序建议

### 新用户
1. START_HERE.md
2. QUICK_REFERENCE.md
3. 使用指南.md

### 管理员
1. INSTALLATION.md
2. DEPLOYMENT_CHECKLIST.md
3. MODULE_STRUCTURE.md

### 开发者
1. MODULE_STRUCTURE.md
2. PROJECT_SUMMARY.md
3. 源代码文件

---

## 🔍 快速查找

### 想了解...

- **如何安装？** → INSTALLATION.md
- **如何使用？** → 使用指南.md
- **快速参考？** → QUICK_REFERENCE.md
- **技术架构？** → MODULE_STRUCTURE.md
- **项目总结？** → PROJECT_SUMMARY.md
- **文件说明？** → 本文件（FILE_LIST.md）

---

**版本：** 18.0.1.0.0  
**更新：** 2024  
**文件总数：** 28个（包含目录）
