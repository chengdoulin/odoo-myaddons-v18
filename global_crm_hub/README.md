# Global CRM Hub

版本：18.0.2.4.0 | 作者：sander lin | 许可证：LGPL-3

---

## 概述

Hub-and-Spoke 全球 CRM 数据同步系统的**中心端模块**，安装在总部 Odoo 服务器上。负责创建专用同步账户、配置访问控制规则，向各分支机构的 Spoke 服务器提供只读的客户数据 API。

---

## 系统架构

```
┌──────────────────────────────────────┐
│   Hub 服务器（总部）                  │
│   global_crm_hub                     │
│   - crm_sync_bot 用户                │
│   - 访问控制：仅正式合作客户          │
│   - 多公司支持：每家公司可指定专属bot │
└──────────────┬───────────────────────┘
               │  XML-RPC over HTTPS（单向推送）
       ┌───────┴────────┐
       ▼                ▼
  ┌─────────┐      ┌─────────┐
  │ Spoke A │      │ Spoke B │
  │ 分支机构│      │ 分支机构│
  └─────────┘      └─────────┘
```

---

## 功能说明

### 1. 同步机器人用户（crm_sync_bot）
- 安装后自动创建，登录名：`crm_sync_bot`
- 仅有 `res.partner` 的只读权限（无写入、创建、删除）
- 通过 Record Rule 限制只能访问 `is_official_cooperation = True` 的客户

### 2. 多公司支持
- 公司设置页面新增 **CRM Sync** 标签页
- 可为每家公司指定专属的 sync bot 用户
- Spoke 端通过 `hub_company_id` 参数精确指定同步哪家公司的客户

### 3. 访问控制
- Record Rule：`[('is_official_cooperation', '=', True)]`
- 只有合作阶段为"正式合作"的客户才对 Spoke 可见
- 依赖 `partner_official_stage_notify` 模块的 `is_official_cooperation` 字段

---

## 依赖模块

| 模块 | 说明 |
|------|------|
| `base` | Odoo 基础 |
| `crm` | CRM 模块 |
| `partner_official_stage_notify` | 提供 `is_official_cooperation` 字段 |

---

## 安装步骤

1. 将 `global_crm_hub` 复制到 addons 目录
2. 升级模块列表并安装：
   ```bash
   python odoo-bin -c config/odoo18.conf -i global_crm_hub -d <database> --stop-after-init
   ```
3. 安装完成后，进入 **设置 → 用户** 找到 `CRM Sync Bot`，生成 API Key
4. 将 API Key 配置到各 Spoke 服务器的同步配置中

---

## 配置

### 生成 API Key
1. 以管理员身份登录
2. 进入 **设置 → 用户 → CRM Sync Bot**
3. 点击 **操作 → 生成 API Key**
4. 复制 Key，填入 Spoke 端同步配置的 `API Key` 字段

### 多公司配置
1. 进入 **设置 → 公司 → 选择公司**
2. 切换到 **CRM Sync** 标签页
3. 指定该公司专属的 sync bot 用户

---

## 安全说明

- sync bot 用户**只读**，无法修改任何数据
- 仅"正式合作"客户对外可见，其他客户完全隔离
- 建议 Hub 服务器配置 HTTPS，并限制 Spoke IP 的防火墙规则
- API Key 请定期轮换

---

## 版本历史

### 18.0.2.4.0 (2026-03-23)
- 与 global_crm_spoke 版本号对齐

### 18.0.2.0.0 (2026-03-15)
- 新增多公司支持：公司设置页面加入 CRM Sync 标签页，可为每家公司指定专属 sync bot 用户
- `res.company` 新增 `crm_sync_bot_user_id` 字段

### 18.0.1.1.0 (2026-03-15)
- 同步触发条件从 `partner_tier_validation`（`state='confirmed'`）改为 `partner_official_stage_notify`（`is_official_cooperation=True`）
- Record Rule 过滤条件同步更新

### 18.0.1.0.0
- 初始版本
- 创建 crm_sync_bot 用户
- 配置只读访问控制规则
