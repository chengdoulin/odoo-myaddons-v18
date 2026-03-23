# Simple Customer Care - 客户关怀管理模块

## 📋 项目概述

Simple Customer Care 是一个专为 Odoo 18 开发的客户关怀管理模块，提供了完整的客户关怀解决方案，包括生日管理、访问记录、回访提醒等功能。该模块以仪表板为中心，为业务员提供直观、高效的客户关怀工作平台。

## 🎯 核心功能

### 1. 智能仪表板
- **实时统计显示**：我的客户、今日生日、待回访客户、待处理提醒
- **一键快速操作**：6个核心功能按钮，提高工作效率
- **响应式设计**：适配不同屏幕尺寸

### 2. 生日管理系统
- **灵活生日设置**：支持只填月日或完整生日
- **智能生日提醒**：自动识别今日生日客户
- **个人客户专属**：只针对个人客户，公司客户不显示生日功能

### 3. 访问记录管理
- **多种访问方式**：电话、上门、邮件、会议等
- **访问目的分类**：回访、销售、服务、投诉、生日祝福等
- **自动回访计算**：基于访问记录 + 回访间隔自动计算下次回访日期

### 4. 智能回访系统
- **30天内回访**：显示需要在30天内回访的客户
- **专用列表视图**：优化显示字段，突出重要日期信息
- **自动日期计算**：访问记录创建后自动更新下次回访日期

### 5. 提醒管理
- **多类型提醒**：生日提醒、回访提醒、自定义提醒
- **优先级管理**：低、普通、高、紧急四个级别
- **状态跟踪**：待处理、已完成、已取消

### 6. 权限控制
- **业务员隔离**：每个业务员只能看到分配给自己的客户
- **数据安全**：通过记录规则确保数据访问安全
- **简化权限**：移除复杂权限组，通过业务逻辑控制访问

## 🏗️ 技术架构

### 模块结构
```
simple_customer_care/
├── models/                     # 数据模型
│   ├── simple_model.py        # 主仪表板模型
│   ├── res_partner.py         # 客户扩展模型
│   ├── customer_care_reminder.py  # 提醒模型
│   └── visit_record.py        # 访问记录模型
├── views/                      # 视图文件
│   ├── views_dynamic.xml      # 动态仪表板视图
│   ├── res_partner_views.xml  # 客户视图扩展
│   ├── reminder_views.xml     # 提醒视图
│   ├── visit_record_views.xml # 访问记录视图
│   └── menu.xml              # 菜单配置
├── security/                   # 安全配置
│   ├── security.xml           # 记录规则
│   └── ir.model.access.csv    # 访问权限
├── static/                     # 静态资源
│   ├── description/           # 模块描述
│   └── src/css/              # CSS样式
└── __manifest__.py            # 模块清单
```

### 核心技术实现

#### 1. 实时统计计算
```python
@api.depends()
def _compute_dashboard_stats(self):
    """使用计算字段实现实时统计，不存储数据，每次访问时重新计算"""
    # 实现用户级别的数据统计
```

#### 2. 生日管理算法
```python
def is_birthday_today(self):
    """智能生日匹配算法，支持只有月日的生日记录"""
    # 支持完整生日和月日生日两种格式
```

#### 3. 自动回访计算
```python
@api.model_create_multi
def create(self, vals_list):
    """访问记录创建时自动更新客户回访日期"""
    # 基于访问日期 + 回访间隔自动计算
```

#### 4. 权限控制机制
```xml
<!-- 记录规则：用户只能访问自己的数据 -->
<field name="domain_force">[('user_id', '=', user.id)]</field>
```

#### 5. 视图继承与定制
```xml
<!-- 继承基础客户视图，添加客户关怀功能 -->
<record id="view_partner_form_customer_care" model="ir.ui.view">
    <field name="inherit_id" ref="base.view_partner_form"/>
</record>
```

## 🗄️ 数据库表结构

### 1. simple_customer_care (主仪表板表)
**表名**: `simple_customer_care`
**用途**: 存储仪表板配置和统计数据

| 字段名 | 类型 | 说明 | 索引 |
|--------|------|------|------|
| id | integer | 主键 | PK |
| name | varchar | 仪表板名称 | |
| description | text | 描述信息 | |
| create_date | timestamp | 创建时间 | |
| write_date | timestamp | 修改时间 | |

**BI报表用途**: 系统使用统计、仪表板访问分析

### 2. simple_customer_care_reminder (提醒表)
**表名**: `simple_customer_care_reminder`
**用途**: 存储所有客户关怀提醒记录

| 字段名 | 类型 | 说明 | 索引 |
|--------|------|------|------|
| id | integer | 主键 | PK |
| name | varchar | 提醒标题 | |
| partner_id | integer | 关联客户ID | FK, Index |
| user_id | integer | 负责人ID | FK, Index |
| reminder_type | varchar | 提醒类型(birthday/followup/custom) | Index |
| reminder_date | timestamp | 提醒时间 | Index |
| description | text | 提醒描述 | |
| state | varchar | 状态(pending/done/cancelled) | Index |
| priority | varchar | 优先级(low/normal/high/urgent) | Index |
| company_id | integer | 公司ID | FK |
| create_date | timestamp | 创建时间 | Index |
| write_date | timestamp | 修改时间 | |

**BI报表用途**: 
- 提醒完成率分析
- 业务员工作效率统计
- 客户关怀频次分析
- 提醒类型分布统计

### 3. simple_customer_visit_record (访问记录表)
**表名**: `simple_customer_visit_record`
**用途**: 存储客户访问记录

| 字段名 | 类型 | 说明 | 索引 |
|--------|------|------|------|
| id | integer | 主键 | PK |
| name | varchar | 记录名称(自动生成) | |
| partner_id | integer | 客户ID | FK, Index |
| user_id | integer | 访问人员ID | FK, Index |
| visit_date | timestamp | 访问时间 | Index |
| visit_type | varchar | 访问方式(phone/visit/email/meeting/other) | Index |
| purpose | varchar | 访问目的(followup/sales/service/complaint/birthday/other) | Index |
| content | text | 访问内容 | |
| result | varchar | 访问结果(success/partial/failed/reschedule) | Index |
| next_action | text | 后续行动 | |
| auto_schedule_next | boolean | 自动安排下次回访 | |
| create_date | timestamp | 创建时间 | Index |
| write_date | timestamp | 修改时间 | |

**BI报表用途**:
- 客户访问频次统计
- 访问方式效果分析
- 业务员访问量统计
- 访问成功率分析
- 客户满意度趋势

### 4. res_partner (客户表扩展)
**表名**: `res_partner`
**新增字段**: 客户关怀相关字段

| 字段名 | 类型 | 说明 | 索引 |
|--------|------|------|------|
| birthday_month | varchar | 生日月份(01-12) | Index |
| birthday_day | integer | 生日日期(1-31) | Index |
| birthday_full | date | 完整生日 | Index |
| last_contact_date | timestamp | 最后联系时间 | Index |
| next_followup_date | date | 下次回访日期 | Index |
| followup_interval | integer | 回访间隔天数 | |
| salesperson_id | integer | 负责业务员ID | FK, Index |

**BI报表用途**:
- 生日客户统计
- 回访计划分析
- 业务员客户分配统计
- 客户联系频次分析

## 📊 BI报表建议查询

### 1. 业务员工作效率分析
```sql
-- 业务员月度访问统计
SELECT 
    u.name as 业务员,
    DATE_TRUNC('month', v.visit_date) as 月份,
    COUNT(*) as 访问次数,
    COUNT(DISTINCT v.partner_id) as 访问客户数,
    COUNT(CASE WHEN v.result = 'success' THEN 1 END) as 成功访问数
FROM simple_customer_visit_record v
JOIN res_users u ON v.user_id = u.id
WHERE v.visit_date >= CURRENT_DATE - INTERVAL '6 months'
GROUP BY u.name, DATE_TRUNC('month', v.visit_date)
ORDER BY 月份 DESC, 访问次数 DESC;
```

### 2. 客户关怀完成率统计
```sql
-- 提醒完成率分析
SELECT 
    reminder_type as 提醒类型,
    COUNT(*) as 总提醒数,
    COUNT(CASE WHEN state = 'done' THEN 1 END) as 已完成数,
    ROUND(COUNT(CASE WHEN state = 'done' THEN 1 END) * 100.0 / COUNT(*), 2) as 完成率
FROM simple_customer_care_reminder
WHERE create_date >= CURRENT_DATE - INTERVAL '3 months'
GROUP BY reminder_type;
```

### 3. 生日客户统计
```sql
-- 月度生日客户分布
SELECT 
    birthday_month as 月份,
    COUNT(*) as 生日客户数,
    COUNT(CASE WHEN salesperson_id IS NOT NULL THEN 1 END) as 已分配业务员数
FROM res_partner
WHERE birthday_month IS NOT NULL 
    AND is_company = false
    AND active = true
GROUP BY birthday_month
ORDER BY birthday_month;
```

### 4. 回访计划执行情况
```sql
-- 回访计划执行分析
SELECT 
    u.name as 业务员,
    COUNT(CASE WHEN p.next_followup_date <= CURRENT_DATE THEN 1 END) as 应回访客户数,
    COUNT(v.id) as 实际访问数,
    ROUND(COUNT(v.id) * 100.0 / NULLIF(COUNT(CASE WHEN p.next_followup_date <= CURRENT_DATE THEN 1 END), 0), 2) as 执行率
FROM res_partner p
LEFT JOIN res_users u ON p.salesperson_id = u.id
LEFT JOIN simple_customer_visit_record v ON p.id = v.partner_id 
    AND v.visit_date >= CURRENT_DATE - INTERVAL '30 days'
WHERE p.salesperson_id IS NOT NULL
    AND p.active = true
GROUP BY u.name
HAVING COUNT(CASE WHEN p.next_followup_date <= CURRENT_DATE THEN 1 END) > 0;
```

## 🚀 安装与配置

### 安装步骤
1. 将模块放置在 Odoo addons 目录
2. 重启 Odoo 服务
3. 在应用列表中搜索 "Simple Customer Care"
4. 点击安装

### 升级到 v18.0.1.3.0
```bash
# 使用升级脚本（推荐）
python myaddons/simple_customer_care/upgrade_to_v1.3.0.py --database your_db_name

# 或手动升级
python odoo-bin -u simple_customer_care -d your_database --stop-after-init
```

### 升级后配置
1. **设置CRM团队**：为客户分配合适的CRM团队
2. **检查字段显示**：确认个人/公司客户的字段显示正确
3. **测试新功能**：验证"创建提醒"快速操作

### 配置要点
1. **客户分配**: 为客户设置负责CRM团队（推荐）或直接分配业务员
2. **回访间隔**: 根据业务需要设置客户回访间隔天数
3. **生日信息**: 为个人客户设置生日信息
4. **权限配置**: 确保用户被正确分配到CRM团队

## 🔧 自定义开发

### 扩展新的访问方式
```python
# 在 visit_record.py 中扩展 visit_type 选项
visit_type = fields.Selection([
    ('phone', '电话访问'),
    ('visit', '上门拜访'),
    ('email', '邮件沟通'),
    ('meeting', '会议'),
    ('wechat', '微信沟通'),  # 新增
    ('other', '其他')
], string='访问方式', default='phone', required=True)
```

### 添加新的统计指标
```python
# 在 simple_model.py 中添加新的计算字段
new_stat_count = fields.Integer(
    string='新统计指标',
    compute='_compute_dashboard_stats',
    store=False
)
```

## 📈 性能优化

### 数据库索引建议
```sql
-- 为高频查询字段创建索引
CREATE INDEX idx_partner_salesperson_followup ON res_partner(salesperson_id, next_followup_date);
CREATE INDEX idx_visit_record_date_user ON simple_customer_visit_record(visit_date, user_id);
CREATE INDEX idx_reminder_user_state_date ON simple_customer_care_reminder(user_id, state, reminder_date);
```

### 查询优化
- 使用 `search_count()` 替代 `len(search())`
- 合理使用 `domain` 过滤条件
- 避免在循环中执行数据库查询

## 🐛 故障排除

### 常见问题
1. **应用图标不显示**: 检查权限配置，确保用户有访问权限
2. **统计数据不准确**: 清除浏览器缓存，重新加载页面
3. **生日提醒不工作**: 检查客户生日信息设置是否正确
4. **回访日期计算错误**: 确认客户的回访间隔天数设置

### 日志调试
```bash
# 启用调试模式
--log-handler=odoo.addons.simple_customer_care:DEBUG
```

## 📝 更新日志

### v18.0.1.5.0 (2026-03-23)

**行为变更**
- 授权销售团队字段（`care_team_ids`）改为只读，不再允许在"客户关怀"页签手动设置
- 授权销售团队统一由「销售与采购」页签的 `team_ids` 字段管理，设置一次自动同步到此处
- 页签内新增提示文字，引导用户到正确位置设置

**技术改进**
- 字段从 `team_ids` 改名为 `care_team_ids`，避免与 `customer_access_control` 模块的同名字段冲突
- 关系表 `simple_customer_care_partner_team_rel` 保留不变，`all_clients_list` 模块数据不受影响
- `__manifest__.py` 新增对 `customer_access_control` 模块的依赖，确保加载顺序正确

### v18.0.1.4.0 (2026-03-06)

**新增功能**
- 在 Customer Care 标签页的 Basic Information 组中添加 Attachment 附件字段
- 仅对公司类型显示，使用 many2many_binary widget 支持直接上传多个文档

### v18.0.1.3.0
- 负责业务员改为负责CRM团队，支持团队协作
- 界面优化：生日信息仅个人客户显示，关怀提醒仅公司客户显示

### v18.0.1.2.0
- 完整的客户关怀功能实现，Odoo 18 兼容性优化

## 👥 贡献者

- **开发者**: Sander Lin
- **技术支持**: Kian Company
- **版权**: LGPL-3 License

## 📞 技术支持

如需技术支持或定制开发，请联系：
- 网站: https://www.kian.com.cn
- 邮箱: support@kian.com.cn

---

**Simple Customer Care** - 让客户关怀更简单、更高效！ 🎯