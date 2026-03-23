# Global CRM Spoke

版本：18.0.2.4.0 | 作者：sander lin | 许可证：LGPL-3

---

## 概述

Hub-and-Spoke 全球 CRM 数据同步系统的**分支端模块**，安装在各分支机构的 Odoo 服务器上。通过 XML-RPC 定期从 Hub 服务器拉取"正式合作"客户数据，自动创建或更新本地客户记录。

---

## 系统架构

```
Hub 服务器（总部）
└── global_crm_hub
    ├── crm_sync_bot 用户（只读）
    └── Record Rule：仅正式合作客户可见
              │
              │  XML-RPC over HTTPS（单向，Hub → Spoke）
              ▼
Spoke 服务器（分支机构）
└── global_crm_spoke
    ├── sync.central.config   同步配置
    ├── sync.field.mapping    字段名称映射表
    └── sync.log              同步日志
```

---

## 功能说明

### 1. 同步配置（sync.central.config）
- 存储 Hub 服务器连接参数（URL、数据库名、用户名、API Key）
- 支持手动触发同步（Sync Now）和定时自动同步（每小时）
- `hub_company_id`：指定从 Hub 端哪家公司拉取数据，填 0 则同步所有可访问公司
- 连接状态实时显示（Draft / Connected / Error）

### 2. 同步字段范围

#### 公司类型客户
| 字段 | 说明 |
|------|------|
| `name` | 客户名称 |
| `is_company` | 是否公司类型 |
| `vat` | 税号 |
| `phone` / `email` / `mobile` | 联系方式 |
| `street` / `street2` / `city` / `zip` | 地址 |
| `country_id` / `state_id` | 国家/省份 |
| `website` | 网站 |
| `industry_id` | 行业 |
| `company_id` | 所属 Odoo 公司（多公司归属） |
| `is_official_cooperation` | 正式合作标记 |
| `is_customer` | 是客户（partner_stage 模块字段） |
| `is_restricted` | 限制访问（customer_access_control 模块字段） |
| `team_ids` | 授权销售团队（Many2many） |
| `vertical_ids` | Vertical（Many2many） |
| `existingbrand_ids` | 现有品牌服务（Many2many） |
| `email2` / `registered_address` / `business_registration_no` | 自定义字段（可选） |
| `port_of_discharge` / `open_for_business` | 自定义字段（可选） |

#### 子级联系人
| 字段 | 说明 |
|------|------|
| `name` | 联系人姓名 |
| `title` | 称谓 |
| `function` | 工作职位 |
| `department_id` | 部门（Many2one，通过映射表解析） |
| `email` / `phone` / `mobile` | 联系方式 |
| `website` | Social Media Link |
| `comment` | 备注 |

### 3. 动态字段检测
所有可选字段在 fetch 前通过 `fields_get` 检查 Hub 端是否存在，避免因字段缺失导致整批同步失败。`is_customer`、`is_restricted`、`team_ids` 等模块扩展字段均采用此机制。

### 4. 客户匹配策略（去重）
优先级从高到低：
1. `x_hub_id`：首次同步后最可靠，避免重复创建
2. `vat`：税号唯一匹配
3. `name + phone`：兜底匹配

### 5. 字段名称映射表（sync.field.mapping）
用于处理 Hub 和 Spoke 两端 Many2many / Many2one 字段的记录名称不一致问题。

支持的模型：
- `crm.team`：授权销售团队
- `vertical.option`：Vertical
- `product.brand`：现有品牌服务
- `partner.department`：部门（子级联系人）

操作方式：
- 点击 **Auto Generate from Hub** 按钮，自动从 Hub 拉取所有记录生成映射（默认 Hub Name = Spoke Name）
- 如两端名称不同，手工修改 Spoke Name 即可
- 名称不一致的行橙色高亮提示
- 可通过 `active` 字段停用某条映射而不删除

### 6. 同步日志（sync.log）
每次同步自动记录每条客户的操作结果：
- 同步时间、配置名称
- 客户名称、Hub Partner ID
- 操作类型：新建（绿）/ 更新（蓝）/ 错误（红）
- 所属公司
- 错误信息（如有）

菜单位置：**CRM → 配置 → CRM Sync → Sync Log**

### 7. 多公司支持
`company_id` 字段按公司名称匹配：Hub 端公司名称与 Spoke 端本地公司名称一致时自动对应。

---

## 依赖模块

| 模块 | 说明 |
|------|------|
| `base` | Odoo 基础 |
| `crm` | CRM 模块（提供 crm.team） |

以下模块为**可选依赖**，安装后自动同步对应字段，未安装则跳过：

| 模块 | 同步字段 |
|------|---------|
| `partner_official_stage_notify` | `is_official_cooperation` |
| `partner_stage` | `is_customer` |
| `customer_access_control` | `is_restricted`、`team_ids` |
| `brand_series` | `existingbrand_ids` |
| `partner_custom_fields` | `vertical_ids`、`email2`、`registered_address` 等 |

---

## 安装步骤

```bash
python odoo-bin -c config/odoo18.conf -i global_crm_spoke -d <database> --stop-after-init
```

---

## 配置步骤

1. 进入 **CRM → 配置 → CRM Sync → Central Hub Configuration**
2. 新建配置，填入：
   - Hub Server URL（支持 http:// 和 https://）
   - Database Name
   - Username（默认 `crm_sync_bot`）
   - API Key（从 Hub 端生成）
   - Hub Company ID（0 = 同步所有，填具体 ID 则只同步该公司）
3. 点击 **Test Connection** 验证连接
4. 连接成功后，点击 **Auto Generate from Hub** 生成字段映射表
5. 检查映射表，如有橙色高亮行（名称不一致），手工修改 Spoke Name
6. 点击 **Sync Now** 执行首次全量同步

> **首次同步提示**：如需重新全量同步，在数据库中将 `last_sync_date` 清空即可：
> ```sql
> UPDATE sync_central_config SET last_sync_date = NULL;
> ```

---

## 升级命令

```bash
python odoo-bin -c config/odoo18.conf -u global_crm_spoke -d <database> --stop-after-init
```

---

## 版本历史

### 18.0.2.4.0 (2026-03-23)
- 新增同步 `company_id` 字段（多公司归属），按公司名称匹配本地公司
- 新增 `sync.log` 同步日志模型，记录每次同步的操作明细
- 新增 Sync Log 菜单，支持按配置、操作类型、公司、日期分组筛选

### 18.0.2.3.1 (2026-03-23)
- 修复 `is_customer` 同步失败：将其从 core fetch 字段移至 optional 字段，通过 `fields_get` 动态检测 Hub 端是否存在

### 18.0.2.3.0 (2026-03-23)
- 新增同步 `is_customer`（是客户）、`is_restricted`（限制访问）、`team_ids`（授权销售团队）
- 新增 `sync.field.mapping` 字段名称映射表，支持 Hub/Spoke 两端名称不一致的处理
- 新增 **Auto Generate from Hub** 按钮，一键从 Hub 拉取所有记录生成映射
- 映射表加入 `active`、`notes`、`is_name_match` 字段，名称不一致行橙色高亮
- 新增 `vertical_ids`（Vertical）、`existingbrand_ids`（现有品牌服务）同步
- 子级联系人新增 `department_id` 同步
- 所有 Many2many / Many2one 字段通过映射表解析，支持名称差异容错

### 18.0.2.0.0 (2026-03-15)
- 新增多公司支持：`hub_company_id` 字段，可精确指定从 Hub 哪家公司拉取数据

### 18.0.1.1.0 (2026-03-15)
- 同步触发条件从 `partner_tier_validation`（`state='confirmed'`）改为 `partner_official_stage_notify`（`is_official_cooperation=True`）
- 新增子级联系人同步
- 公司客户同步字段从 9 个扩展至 17 个
- 新增 `x_hub_id` 优先匹配策略，避免重复创建
- 所有可选字段通过 `fields_get` 动态检测，避免因字段缺失导致整批同步失败

### 18.0.1.0.0
- 初始版本
- 同步配置模型、XML-RPC 客户端
- 基础客户匹配（VAT / name+phone）
- 增量同步（基于 write_date）
- 定时任务 + 手动触发
