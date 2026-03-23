# Changelog - Global CRM Spoke

## 18.0.2.4.0 (2026-03-23)

### 新增

- 同步 `company_id` 字段（多公司归属）：从 Hub 端按公司名称匹配 Spoke 端本地公司，匹配成功则写入 `company_id`
- 新增 `sync.log` 模型，每次同步自动记录：同步时间、配置名称、客户名称、Hub ID、操作类型（新建/更新/错误）、所属公司
- 新增 "Sync Log" 菜单（CRM Sync → Sync Log），支持按配置、操作类型、公司、日期分组筛选，错误行红色高亮

---

## 18.0.2.3.1 (2026-03-23)

### 修复

- `is_customer` 字段同步失败问题：将 `is_customer` 从 core fetch 字段列表移至 optional 字段列表，通过 `fields_get` 动态检查 Hub 端是否存在该字段后再加入 fetch 列表。原因：`is_customer` 由 `partner_stage` 模块定义，若 Hub 端未安装该模块，`search_read` 返回的数据中不含此字段，导致 Spoke 端无法同步该值。

---

## 18.0.2.3.0 (2026-03-23)

### 概述

新增同步三个字段：`是客户（is_customer）`、`限制访问（is_restricted）`、`授权销售团队（team_ids）`，确保 Spoke 端客户数据与 Hub 端完全一致。

### 变更详情

- `_execute_sync`：fetch 字段列表加入 `is_customer`、`is_restricted`、`team_ids`
- `_execute_sync`：连接 Hub 后预先拉取所有 CRM 团队，建立 `hub_team_id → local_team_id` 映射字典（按团队名称匹配），避免每条记录单独请求
- `_match_or_create_partner`：新增 `hub_team_name_map` 参数，传递给 `_prepare_partner_vals`
- `_prepare_partner_vals`：新增三个字段的写入逻辑
  - `is_customer`：直接同步布尔值
  - `is_restricted`：检查本地是否安装 `customer_access_control` 模块后再写入
  - `team_ids`：通过预建映射字典转换为本地团队 ID，未匹配的团队跳过并记录 debug 日志

### 升级步骤

```bash
python odoo-bin -c config/od18.conf -u global_crm_spoke -d <database> --stop-after-init
```

---

## 18.0.2.0.0 (2026-03-15)

### 概述

支持多公司独立同步。Spoke 端同步配置新增 `Hub Company ID` 字段，可精确指定从 Hub 端哪家公司拉取客户数据，实现不同分支服务器同步不同公司客户的隔离需求。

### 变更详情

#### Spoke 端
- `sync.central.config` 新增 `hub_company_id` 字段（Integer）
- 查询 domain 加入 `('company_id', '=', hub_company_id)` 过滤（填 0 则不过滤）
- 视图新增 Hub Company ID 输入框

#### Hub 端（global_crm_hub 同步升级至 18.0.2.0.0）
- `res.company` 新增 `crm_sync_bot_user_id` 字段
- 公司设置页面新增 "CRM Sync" tab，可为每家公司指定专属 sync bot 用户

### 升级步骤

```bash
python odoo-bin -c config/od18.conf -u global_crm_hub,global_crm_spoke -d <database> --stop-after-init
```

---

## 18.0.1.1.0 (2026-03-15)

### 概述

本次版本将同步触发依赖从 `partner_tier_validation` 审核流程改为依赖 `partner_official_stage_notify` 模块的"正式合作"状态，同时扩展了同步字段范围，并新增子级联系人同步能力。

---

### 变更详情

#### 1. 同步触发条件变更

**原逻辑：** 依赖 `partner_tier_validation` 模块，只同步 `state='confirmed'`（审核通过）的客户。

**新逻辑：** 依赖 `partner_official_stage_notify` 模块，只同步 `is_official_cooperation=True`（合作阶段为"正式合作"）的客户。

受影响文件：
- `__manifest__.py`：`depends` 中移除 `partner_tier_validation`，Spoke 仅依赖 `base` 和 `crm`
- `models/sync_config.py`：查询 domain 从 `[('state', '=', 'confirmed')]` 改为 `[('is_official_cooperation', '=', True)]`
- `models/sync_config.py`：写入 `is_official_cooperation` 字段时加了字段存在性检查，Spoke 端没有该模块也能正常运行

> **设计原则：** Hub 端负责判断"谁该被同步"（`is_official_cooperation=True`），Spoke 端只负责接收数据，不依赖任何 Hub 端的业务模块。

对应 Hub 端变更（`global_crm_hub`）：
- `__manifest__.py`：依赖从 `partner_tier_validation` 改为 `partner_official_stage_notify`
- `security/record_rules.xml`：record rule 过滤条件从 `state='confirmed'` 改为 `is_official_cooperation=True`

---

#### 2. 公司客户同步字段扩展

**原同步字段：** `id, name, vat, phone, email, street, city, country_id, state, write_date`

**新同步字段：**

| 字段 | 说明 |
|------|------|
| `id` | Hub 端记录 ID |
| `name` | 客户名称 |
| `is_company` | 是否公司类型 |
| `vat` | 税号 |
| `phone` | 电话（正式合作必填） |
| `email` | 邮箱（正式合作必填） |
| `mobile` | 手机 |
| `street` | 地址行1 |
| `street2` | 地址行2 |
| `city` | 城市 |
| `zip` | 邮编 |
| `country_id` | 国家 |
| `state_id` | 省/州 |
| `website` | 网站 |
| `industry_id` | 行业 |
| `is_official_cooperation` | 正式合作标记 |
| `write_date` | 最后修改时间（增量同步用） |

---

#### 3. 新增子级联系人同步

公司类型客户同步完成后，自动拉取并同步其在 Hub 端的子级联系人（`type='contact'`）。

**子联系人同步字段：**

| 字段 | 说明 |
|------|------|
| `name` | 联系人姓名（必填） |
| `title` | 称谓 |
| `function` | 工作职位 |
| `department` | 部门 |
| `website` | Social Media Link |
| `email` | 邮箱（审核阶段必填） |
| `phone` | 电话（审核阶段必填） |
| `mobile` | 手机 |
| `comment` | 备注/备用邮箱 |

**子联系人匹配策略（优先级从高到低）：**
1. `x_hub_id` 匹配（首次同步后最可靠）
2. `name + parent_id` 匹配（兜底）
3. 无匹配则新建

**新增方法：**
- `_sync_child_contacts(uid, models, company_data)` — 拉取并同步子联系人主入口
- `_prepare_child_contact_vals(child_data, local_parent_id)` — 准备子联系人写入值

---

#### 4. 父级客户匹配策略优化

新增 `_find_local_partner(partner_data)` 方法，统一处理本地记录查找逻辑。

**匹配优先级（从高到低）：**
1. `x_hub_id`（首次同步后最可靠，避免重复创建）
2. `vat`（税号唯一匹配）
3. `name + phone`（兜底）

`_match_or_create_partner()` 同步新增 `x_hub_id` 作为第一优先匹配策略。

---

#### 5. 字段锁定更新

`models/res_partner.py` 中同步来源为 `central_hub` 的记录，锁定字段列表调整：

| 原锁定字段 | 新锁定字段 |
|-----------|-----------|
| name | name |
| vat | vat |
| phone | phone |
| email | email |
| ~~validated~~ | is_official_cooperation |

---

### 升级步骤

```bash
# 同时升级 hub 和 spoke 两个模块
python odoo-bin -c config/od18.conf \
    -u global_crm_hub,global_crm_spoke \
    -d <database> --stop-after-init
```

升级前确认：
- `partner_official_stage_notify` 模块已安装
- Hub 端和 Spoke 端同步升级，两端版本需保持一致
- Hub 端 sync_bot 用户权限无需额外调整（record rule 自动更新）

---

### 版本对比

| 项目 | 18.0.1.0.0 | 18.0.1.1.0 |
|------|-----------|-----------|
| 同步触发依赖 | partner_tier_validation | partner_official_stage_notify |
| 同步条件 | state='confirmed' | is_official_cooperation=True |
| 公司同步字段数 | 9 | 17 |
| 子联系人同步 | ❌ | ✅ |
| Hub ID 优先匹配 | ❌ | ✅ |
