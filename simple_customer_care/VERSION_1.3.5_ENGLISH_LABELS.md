# Simple Customer Care v1.3.5 - English Labels Update

## 版本信息
- **版本号**: 18.0.1.3.5
- **更新日期**: 2026-02-10
- **更新类型**: 界面优化 + 功能调整

## 更新概述

本次更新将所有字段标签改为英文显示，并优化了访问方式选项，合并"电话访问"和"会议"为"Follow-up Call / Online Meeting"。

## 主要变更

### 1. 访问方式优化

#### visit_record.py - 访问方式字段
**变更前**:
```python
visit_type = fields.Selection([
    ('phone', '电话访问'),
    ('visit', '上门拜访'),
    ('email', '邮件沟通'),
    ('meeting', '会议'),
    ('other', '其他')
], ...)
```

**变更后**:
```python
visit_type = fields.Selection([
    ('call_meeting', 'Follow-up Call / Online Meeting'),  # 合并电话和会议
    ('visit', 'In-Person Visit'),
    ('email', 'Email Communication'),
    ('other', 'Other')
], ...)
```

**原因**: 现代沟通方式多样化，电话、视频会议、在线聊天等都属于远程沟通，合并为一个选项更符合实际使用场景。

### 2. 字段标签英文化

#### res_partner.py - 客户关怀字段
所有字段标签改为英文：

| 旧标签（中文） | 新标签（英文） |
|--------------|--------------|
| 生日月份 | Birthday Month |
| 生日日期 | Birthday Day |
| 完整生日 | Full Birthday |
| 最后联系时间 | Last Contact Date |
| 下次回访日期 | Next Follow-up Date |
| 回访间隔(天) | Follow-up Interval (Days) |
| 负责CRM团队 | Authorized CRM Teams |
| 关怀提醒 | Care Reminders |
| 访问记录 | Visit Records |

月份选项也改为英文：
- 1月 → January
- 2月 → February
- ... (以此类推)

#### visit_record.py - 访问记录字段

| 旧标签（中文） | 新标签（英文） |
|--------------|--------------|
| 访问记录 | Visit Record |
| 客户 | Customer |
| 访问人员 | Visitor |
| 访问时间 | Visit Date |
| 访问方式 | Visit Type |
| 访问目的 | Visit Purpose |
| 访问内容 | Visit Content |
| 访问结果 | Visit Result |
| 后续行动 | Next Action |
| 自动安排下次回访 | Auto Schedule Next Visit |

**访问目的选项**:
- 定期回访 → Regular Follow-up
- 销售拜访 → Sales Visit
- 售后服务 → After-sales Service
- 投诉处理 → Complaint Handling
- 生日祝福 → Birthday Greeting
- 其他 → Other

**访问结果选项**:
- 成功 → Success
- 部分成功 → Partial Success
- 失败 → Failed
- 需要重新安排 → Need to Reschedule

#### customer_care_reminder.py - 提醒字段

| 旧标签（中文） | 新标签（英文） |
|--------------|--------------|
| 提醒标题 | Reminder Title |
| 客户 | Customer |
| 负责人 | Responsible |
| 提醒类型 | Reminder Type |
| 提醒时间 | Reminder Date |
| 描述 | Description |
| 状态 | Status |
| 优先级 | Priority |
| 公司 | Company |

**提醒类型选项**:
- 回访提醒 → Follow-up Reminder
- 自定义提醒 → Custom Reminder

**状态选项**:
- 待处理 → Pending
- 已完成 → Done
- 已取消 → Cancelled

**优先级选项**:
- 低 → Low
- 普通 → Normal
- 高 → High
- 紧急 → Urgent

### 3. 视图标签英文化

#### res_partner_views.xml - 客户关怀页签

| 旧标签（中文） | 新标签（英文） |
|--------------|--------------|
| 客户关怀 | Customer Care |
| 基本信息 | Basic Information |
| 回访管理 | Visit Management |
| 生日信息 | Birthday Information |
| 更新联系时间 | Update Contact Time |
| 关怀提醒 | Care Reminders |
| 访问记录 | Visit Records |

**提示信息**:
- 旧: "提示：可以只填写月份和日期，或者填写完整生日。"
- 新: "Tip: You can fill in only the month and day, or the full birthday."

#### visit_record_views.xml - 访问记录视图

| 旧标签（中文） | 新标签（英文） |
|--------------|--------------|
| 访问记录 | Visit Record |
| 安排下次回访 | Schedule Next Visit |
| 创建提醒 | Create Reminder |
| 基本信息 | Basic Information |
| 访问详情 | Visit Details |
| 访问内容 | Visit Content |
| 后续行动 | Next Action |
| 客户信息 | Customer Information |

**占位符文本**:
- 旧: "请描述访问的具体内容..."
- 新: "Please describe the specific content of the visit..."

- 旧: "基于此次访问需要采取的后续行动..."
- 新: "Follow-up actions needed based on this visit..."

**提示信息**:
- 旧: "提示：访问记录保存后，系统会自动更新客户的最后联系时间，并根据回访间隔计算下次回访日期。"
- 新: "Tip: After saving the visit record, the system will automatically update the customer's last contact time and calculate the next follow-up date based on the follow-up interval."

#### reminder_views.xml - 提醒视图

| 旧标签（中文） | 新标签（英文） |
|--------------|--------------|
| 关怀提醒 | Care Reminder |
| 标记完成 | Mark as Done |
| 取消 | Cancel |
| 描述 | Description |

**占位符文本**:
- 旧: "输入提醒的详细描述..."
- 新: "Enter detailed description of the reminder..."

## 数据迁移注意事项

### ⚠️ 重要提示

由于访问方式字段的选项值发生了变化，现有的访问记录数据需要迁移：

**旧值 → 新值映射**:
- `phone` (电话访问) → `call_meeting` (Follow-up Call / Online Meeting)
- `meeting` (会议) → `call_meeting` (Follow-up Call / Online Meeting)
- `visit` (上门拜访) → `visit` (In-Person Visit) - 保持不变
- `email` (邮件沟通) → `email` (Email Communication) - 保持不变
- `other` (其他) → `other` (Other) - 保持不变

### 数据迁移脚本

在升级模块后，需要在 Odoo 后台执行以下 Python 代码来迁移数据：

```python
# 在 Odoo 后台 -> 技术 -> Python 代码中执行

# 将 'phone' 和 'meeting' 都改为 'call_meeting'
visit_records = env['simple.customer.visit.record'].search([
    ('visit_type', 'in', ['phone', 'meeting'])
])

for record in visit_records:
    record.write({'visit_type': 'call_meeting'})

print(f"已迁移 {len(visit_records)} 条访问记录")
```

## 多语言支持

### 翻译文件更新

所有字段标签现在默认为英文，可以通过 Odoo 的翻译功能添加中文翻译：

1. 进入 **设置 > 翻译 > 导入/导出 > 导出翻译**
2. 选择语言：简体中文 (zh_CN)
3. 选择模块：Simple Customer Care
4. 导出 PO 文件
5. 编辑翻译
6. 重新导入

### 建议的中文翻译

可以参考以下翻译对照表创建 `zh_CN.po` 文件：

```po
# Customer Care Tab
msgid "Customer Care"
msgstr "客户关怀"

msgid "Basic Information"
msgstr "基本信息"

msgid "Visit Management"
msgstr "回访管理"

msgid "Birthday Information"
msgstr "生日信息"

# Visit Type
msgid "Follow-up Call / Online Meeting"
msgstr "电话回访/在线会议"

msgid "In-Person Visit"
msgstr "上门拜访"

msgid "Email Communication"
msgstr "邮件沟通"

# Visit Purpose
msgid "Regular Follow-up"
msgstr "定期回访"

msgid "Sales Visit"
msgstr "销售拜访"

msgid "After-sales Service"
msgstr "售后服务"

msgid "Complaint Handling"
msgstr "投诉处理"

msgid "Birthday Greeting"
msgstr "生日祝福"

# ... 更多翻译
```

## 升级步骤

### 1. 备份数据库
```bash
# 强烈建议在升级前备份数据库
```

### 2. 停止 Odoo 服务
```bash
# Windows: 停止 Odoo 服务
# Linux: sudo systemctl stop odoo
```

### 3. 更新模块文件
确保新版本的模块文件已部署

### 4. 启动 Odoo 服务
```bash
# Windows: 启动 Odoo 服务
# Linux: sudo systemctl start odoo
```

### 5. 升级模块
1. 登录 Odoo
2. 进入 **应用** 菜单
3. 搜索 "Simple Customer Care"
4. 点击 **升级** 按钮

### 6. 执行数据迁移
运行上面提供的数据迁移脚本

### 7. 验证功能
- 检查访问方式选项是否正确
- 检查所有字段标签是否为英文
- 测试创建新的访问记录
- 验证现有数据显示正常

### 8. 添加中文翻译（可选）
如果需要中文界面，按照上面的多语言支持步骤添加翻译

## 功能影响

### 正面影响
1. **国际化支持**: 英文标签更适合国际团队使用
2. **简化选项**: 合并访问方式减少选择困扰
3. **符合实际**: 反映现代沟通方式的多样性
4. **易于翻译**: 标准英文标签便于翻译成其他语言

### 需要注意
1. **数据迁移**: 必须执行数据迁移脚本
2. **用户培训**: 通知用户界面语言变更
3. **翻译工作**: 如需中文界面需添加翻译

## 测试清单

### 基本功能测试
- [ ] 创建新的访问记录
- [ ] 选择"Follow-up Call / Online Meeting"选项
- [ ] 所有字段标签显示为英文
- [ ] 客户关怀页签显示正常

### 数据迁移测试
- [ ] 旧的"电话访问"记录显示为"Follow-up Call / Online Meeting"
- [ ] 旧的"会议"记录显示为"Follow-up Call / Online Meeting"
- [ ] 其他访问方式记录保持不变

### 多语言测试
- [ ] 英文界面显示正常
- [ ] 中文翻译（如已添加）显示正常
- [ ] 语言切换功能正常

## 回滚步骤

如果升级后遇到问题：

1. 恢复数据库备份
2. 恢复旧版本模块文件（v1.3.4）
3. 重启 Odoo 服务

## 技术支持

- **作者**: sander lin
- **网站**: https://www.kian.com.cn
- **版本**: 18.0.1.3.5
- **日期**: 2026-02-10

## 相关文档

- `VERSION_1.3.4_MULTI_TEAM_UPDATE.md` - 多团队支持更新
- `UPGRADE_TO_V1.3.4_CN.md` - v1.3.4 升级指南
- `VERSION_1.3.5_ENGLISH_LABELS.md` - 本文档

## 版本历史

- **v1.3.5** (2026-02-10): 英文标签 + 访问方式优化
- **v1.3.4** (2026-02-10): 多团队支持
- **v1.3.3** (2026-02-10): 访问记录客户过滤
- **v1.3.2** (之前): 基础功能
