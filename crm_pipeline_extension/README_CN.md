# CRM Pipeline Extension - 中文说明

## 📌 模块简介

CRM Pipeline Extension 是一个Odoo 18的CRM扩展模块，用于增强Pipeline的阶段管理和日期跟踪功能。

**主要功能：**
- ✅ Lost阶段管理（强制填写丢单原因）
- ✅ DueDate阶段管理（自动检测过期商机）
- ✅ Expected Closing字段（必填，带变更历史跟踪）
- ✅ 机率字段（v1.4.0新增，必填选择字段）
- ✅ Pipeline卡片视图增强（显示多个日期和机率信息）
- ✅ 筛选器增强（已过期、即将过期）

---

## 🚀 快速开始

### 1. 安装
```bash
# 复制模块到addons目录
cp -r crm_pipeline_extension /path/to/odoo/addons/

# 重启Odoo
sudo systemctl restart odoo

# 在Odoo界面中安装
应用 → 更新应用列表 → 搜索"CRM Pipeline Extension" → 安装
```

### 2. 配置
- 为现有商机设置Expected Closing
- 为现有商机设置机率等级
- 检查Lost和DueDate阶段
- 查看默认丢单原因

### 3. 使用
- 创建商机时填写Expected Closing（必填）
- 创建商机时选择机率等级（必填）
- 点击Lost时选择原因（必填）
- 使用筛选器查看过期商机

---

## 📚 文档导航

| 文档 | 说明 | 适用对象 |
|------|------|----------|
| [INSTALLATION.md](INSTALLATION.md) | 详细安装说明 | 系统管理员 |
| [使用指南.md](使用指南.md) | 完整使用指南 | 所有用户 |
| [QUICK_REFERENCE.md](QUICK_REFERENCE.md) | 快速参考卡 | 日常用户 |
| [DEPLOYMENT_CHECKLIST.md](DEPLOYMENT_CHECKLIST.md) | 部署检查清单 | 实施顾问 |
| [MODULE_STRUCTURE.md](MODULE_STRUCTURE.md) | 模块结构说明 | 开发人员 |
| [CHANGELOG.md](CHANGELOG.md) | 版本更新日志 | 所有人 |

---

## 🎯 核心功能

### 1. Lost阶段管理

**功能：**
- 点击Lost按钮时强制填写丢单原因
- 自动归类到Lost阶段
- 提供6个默认丢单原因

**使用：**
```
打开商机 → 点击Lost → 选择原因（必填）→ 提交
```

**默认丢单原因：**
- 价格太高
- 选择了竞争对手
- 客户没有预算
- 客户无响应
- 时机不对
- 其他原因

---

### 2. DueDate阶段管理

**功能：**
- 自动检测过期商机（当前日期 > Due Date）
- 自动移动到DueDate (Overdue)阶段
- 显示过期天数提醒
- 定时任务每天自动检查

**显示：**
- 🔴 红色日期
- 🏷️ 过期天数徽章

---

### 3. Expected Closing字段

**特性：**
- ✅ 必填字段
- 📝 自动记录变更历史
- 📅 保存上次日期
- ⏰ 记录修订时间
- 🔍 自动计算过期状态

**变更跟踪：**
- Previous Expected Closing：上一次的日期
- Revision Date：最后修订时间

---

### 4. 机率字段 (v1.4.0新增)

**特性：**
- ✅ 必填字段
- 📊 4个机率等级选项
- 📝 自动记录变更历史
- 💼 显示在销售员字段后面
- 📱 在卡片视图中显示

**可选值：**
- < 25%：成功机率较低
- < 50%：成功机率一般
- < 75%：成功机率较高
- < 100%：成功机率很高

**使用场景：**
- 评估商机质量
- 预测销售成功率
- 优先级排序
- 销售漏斗分析

---

### 5. Pipeline卡片视图增强

**卡片显示：**
```
📅 创建日期: 2026-03-13
✅ Expected Closing: 2026-03-17
📊 机率: < 75%
✏️ 最后修订: 2026-03-10
```

**颜色标记：**
- 正常：黑色文字
- 过期：红色文字 + 红色徽章

---

### 6. 筛选器增强

**新增筛选器：**
- **已过期**：显示所有过期商机
- **即将过期**：显示7天内到期的商机

**分组功能：**
- 按Due Date分组查看

---

## 💼 业务场景

### 场景1：销售跟进管理
**问题：**需要严格控制商机跟进时间  
**解决：**设置Expected Closing → 设置机率等级 → 使用"即将过期"筛选器 → 及时跟进

### 场景2：丢单分析
**问题：**需要了解丢单原因  
**解决：**强制填写Lost原因 → 定期分析 → 改进策略

### 场景3：商机审计
**问题：**需要追踪日期变更历史  
**解决：**自动记录Expected Closing变更 → 查看历史 → 审计评估

### 场景4：销售预测 (v1.4.0新增)
**问题：**需要评估商机成功可能性  
**解决：**设置机率等级 → 按机率筛选 → 预测销售额

---

## 🔧 技术信息

### 依赖
- Odoo 18.0
- crm模块

### 新增模型字段

**crm.lead:**
- date_deadline (Date, 必填) - Expected Closing
- previous_date_deadline (Date) - 上次Expected Closing
- date_deadline_revision_date (Datetime) - 修订时间
- probability_level (Selection, 必填) - 机率等级 (v1.4.0新增)
- create_date_display (Date, 计算) - 创建日期显示
- date_deadline_revision_date_display (Date, 计算) - 修订日期显示
- date_closed_display (Date, 计算) - 关闭日期显示

**crm.stage:**
- is_overdue_stage (Boolean)

### 新增数据
- 2个阶段（Lost, DueDate）
- 6个丢单原因
- 1个定时任务

---

## 📊 数据流程

### 创建商机
```
用户创建 → 检查date_deadline → 检查probability_level → 保存
```

### 修改Expected Closing
```
用户修改 → 记录历史 → 检查过期 → 自动移动阶段
```

### 修改机率 (v1.4.0新增)
```
用户修改 → 记录变更历史 → 保存
```

### 标记Lost
```
点击Lost → 打开向导 → 选择原因（必填）→ 移动到Lost阶段
```

### 定时检查
```
每天执行 → 查找过期商机 → 自动更新阶段
```

---

## ⚙️ 配置路径

| 功能 | 路径 |
|------|------|
| 管理阶段 | CRM → 配置 → Stages |
| 管理丢单原因 | CRM → 配置 → Lost Reasons |
| 定时任务 | 设置 → 技术 → 自动化 → 计划任务 |
| 查看商机 | CRM → Pipeline |

---

## 🆘 常见问题

**Q: 现有商机没有机率等级怎么办？**  
A: 需要手动设置或使用Odoo Shell批量更新

**Q: 现有商机没有Expected Closing怎么办？**  
A: 需要手动设置或使用Odoo Shell批量更新

**Q: 如何禁用自动移动到DueDate阶段？**  
A: 停用定时任务或修改代码

**Q: Expected Closing和机率字段有什么关系？**  
A: Expected Closing是预期成交日期，机率是成功可能性评估，两者独立但互补

**Q: 过期商机会自动Lost吗？**  
A: 不会，只移到DueDate阶段，需手动决定

**Q: 可以修改Lost和DueDate阶段吗？**  
A: 可以，但不建议删除

**Q: 机率字段和系统标准的probability字段有什么区别？**  
A: probability_level是分级选择（< 25%, < 50%等），probability是百分比数值（0-100）

---

## 📝 最佳实践

### Expected Closing设置
- 新商机：7-30天
- 跟进中：根据反馈调整
- 即将成交：较短期限

### 机率等级设置 (v1.4.0新增)
- < 25%：初步接触，客户兴趣不明确
- < 50%：有意向，但存在较多障碍
- < 75%：意向明确，正在商谈细节
- < 100%：基本确定，等待最终确认

### 日常工作流程
1. 早上查看"即将过期"
2. 更新商机状态和机率
3. 调整Expected Closing
4. 及时标记Lost

### 每周审查
- 查看"已过期"商机
- 分析丢单原因
- 按机率等级分析商机质量
- 优化跟进策略

---

## 🧪 测试

### 运行测试
```bash
./odoo-bin -d your_database -i crm_pipeline_extension --test-enable --stop-after-init
```

### 测试覆盖
- Expected Closing必填验证
- Expected Closing变更跟踪
- 机率字段必填验证 (v1.4.0)
- 机率变更跟踪 (v1.4.0)
- 过期检测
- 自动阶段移动
- Lost原因必填

---

## 📦 文件结构

```
crm_pipeline_extension/
├── models/              # 模型
│   ├── crm_lead.py
│   └── crm_stage.py
├── wizard/              # 向导
│   └── crm_lead_lost.py
├── views/               # 视图
│   └── crm_lead_views.xml
├── data/                # 数据
│   ├── crm_stage_data.xml
│   ├── crm_lost_reason_data.xml
│   └── ir_cron_data.xml
├── security/            # 权限
│   └── ir.model.access.csv
├── tests/               # 测试
│   └── test_crm_pipeline_extension.py
└── static/              # 静态资源
    └── description/
        └── index.html
```

---

## 🔄 升级

### 升级步骤
1. 备份数据库
2. 替换模块文件
3. 重启Odoo
4. 升级模块：`-u crm_pipeline_extension`

---

## 📞 支持

### 获取帮助
1. 查看文档（使用指南.md）
2. 查看常见问题
3. 检查日志文件
4. 联系技术支持

### 日志位置
- Linux: `/var/log/odoo/odoo.log`
- Windows: `C:\Program Files\Odoo\server\odoo.log`

---

## 📄 许可证

LGPL-3

---

## 👥 作者

Your Company  
https://www.yourcompany.com

---

## 🌟 版本

**当前版本：** 18.0.1.4.0  
**发布日期：** 2026-03-13  
**Odoo版本：** 18.0

### 版本历史

#### v1.4.0 (2026-03-13)
- ✨ 新增机率字段（Probability）
- 📊 可选值：< 25%, < 50%, < 75%, < 100%
- 📍 字段位置：销售员字段后面
- 📱 在Pipeline卡片视图中显示机率信息
- 📝 启用变更跟踪功能
- 🔧 优化字段布局

#### v1.3.9
- 🔧 优化DueDate阶段管理
- 📝 改进日期变更跟踪
- 🐛 修复已知问题

#### v1.0.0
- 🎉 初始版本发布
- ✅ Lost阶段管理
- ✅ DueDate阶段管理
- ✅ Expected Closing字段增强

---

## 📈 未来计划

- [ ] Expected Closing提醒通知
- [ ] Expected Closing延期审批流程
- [ ] 丢单原因统计报表
- [ ] 过期商机自动分配
- [ ] 多级审批Lost流程
- [ ] Expected Closing批量修改工具
- [ ] 日历视图集成
- [ ] Expected Closing预测功能
- [ ] 机率等级自动评估 (AI)
- [ ] 按机率等级的销售漏斗分析
- [ ] 机率变更趋势图表

---

**感谢使用 CRM Pipeline Extension！**

如有问题或建议，欢迎反馈。
