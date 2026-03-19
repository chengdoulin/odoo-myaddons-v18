# Simple Customer Care v1.3.6 - Window Titles Update

## 版本信息
- **版本号**: 18.0.1.3.6
- **更新日期**: 2026-02-10
- **更新类型**: 界面完善

## 更新概述

本次更新将所有窗口标题、按钮文字和动态生成的文本改为英文，完成了 v1.3.5 的英文化工作。

## 主要变更

### 1. 窗口标题英文化

#### simple_model.py
| 旧标题（中文） | 新标题（英文） |
|--------------|--------------|
| 我的客户 | My Customers |
| 创建关怀提醒 | Create Care Reminder |
| 创建访问记录 | Create Visit Record |
| 我的访问记录 | My Visit Records |
| 今日生日客户 | Today Birthday Customers |
| 待处理提醒 | Pending Reminders |
| 待回访客户（30天内） | Pending Follow-ups (Within 30 Days) |

#### visit_record.py
| 旧标题（中文） | 新标题（英文） |
|--------------|--------------|
| 新访问记录 | New Visit Record |
| 创建关怀提醒 | Create Care Reminder |

### 2. 字段标签英文化

#### simple_model.py - 统计字段
| 旧标签（中文） | 新标签（英文） |
|--------------|--------------|
| 我的客户数量 | My Customers Count |
| 今日生日数量 | Today Birthdays Count |
| 待处理提醒数量 | Pending Reminders Count |
| 待回访客户数量 | Pending Follow-ups Count |

### 3. 动态文本英文化

#### customer_care_reminder.py
**提醒标题和描述**:
- 旧: `{partner.name} 的回访提醒`
- 新: `Follow-up Reminder for {partner.name}`

- 旧: `需要回访客户 {partner.name}，了解近期需求和满意度。\n最后联系：{partner.last_contact_date}`
- 新: `Need to follow up with customer {partner.name} to understand recent needs and satisfaction.\nLast contact: {partner.last_contact_date}`

#### visit_record.py
**基于访问记录创建的提醒**:
- 旧: `基于访问记录的提醒 - {self.partner_id.name}`
- 新: `Reminder based on visit record - {self.partner_id.name}`

- 旧: `基于 {self.visit_date.strftime("%Y-%m-%d")} 的访问记录创建的提醒`
- 新: `Reminder created based on visit record from {self.visit_date.strftime("%Y-%m-%d")}`

## 完整的英文化清单

### ✅ 已完成
1. 字段标签（v1.3.5）
2. 视图标题和组名（v1.3.5）
3. 选项值标签（v1.3.5）
4. 窗口标题（v1.3.6）
5. 按钮文字（v1.3.6）
6. 动态生成的文本（v1.3.6）
7. 统计字段标签（v1.3.6）

### 📝 注释和文档字符串
Python 代码中的注释和文档字符串也已更新为英文，便于国际团队理解代码。

## 升级步骤

### 1. 重启 Odoo 服务
```bash
# Windows: 重启 Odoo 服务
# Linux: sudo systemctl restart odoo
```

### 2. 升级模块
1. 登录 Odoo
2. 进入 **应用** 菜单
3. 搜索 "Simple Customer Care"
4. 点击 **升级** 按钮

### 3. 清除浏览器缓存
按 Ctrl+Shift+Delete 或 Ctrl+F5 清除缓存

### 4. 验证功能
- [ ] 打开"创建关怀提醒"窗口，检查标题是否为英文
- [ ] 打开"创建访问记录"窗口，检查标题是否为英文
- [ ] 查看仪表板，检查统计字段标签是否为英文
- [ ] 创建新的提醒，检查自动生成的文本是否为英文

## 界面效果

### 窗口标题
- 创建提醒窗口: "Create Care Reminder"
- 创建访问记录窗口: "Create Visit Record"
- 我的客户列表: "My Customers"
- 今日生日列表: "Today Birthday Customers"

### 按钮文字
- 安排下次回访: "Schedule Next Visit"
- 创建提醒: "Create Reminder"
- 标记完成: "Mark as Done"
- 取消: "Cancel"

### 统计卡片
- My Customers Count: XX
- Today Birthdays Count: XX
- Pending Reminders Count: XX
- Pending Follow-ups Count: XX

## 多语言支持

如需中文界面，可以通过 Odoo 的翻译功能添加中文翻译：

1. 进入 **设置** -> **翻译** -> **导入/导出** -> **导出翻译**
2. 选择语言：简体中文 (zh_CN)
3. 选择模块：Simple Customer Care
4. 导出 PO 文件
5. 添加翻译
6. 重新导入

## 技术细节

### 窗口标题的定义位置
窗口标题在 Python 代码的 action 方法中定义：

```python
return {
    'type': 'ir.actions.act_window',
    'name': 'Create Care Reminder',  # 窗口标题
    'res_model': 'simple.customer.care.reminder',
    'view_mode': 'form',
    'target': 'new',
}
```

### 动态文本的生成
动态文本使用 Python f-string 生成：

```python
'default_name': f'Reminder based on visit record - {self.partner_id.name}'
```

## 测试清单

### 基本功能测试
- [ ] 所有窗口标题显示为英文
- [ ] 所有按钮文字显示为英文
- [ ] 统计字段标签显示为英文
- [ ] 自动生成的提醒标题为英文
- [ ] 自动生成的提醒描述为英文

### 功能完整性测试
- [ ] 创建提醒功能正常
- [ ] 创建访问记录功能正常
- [ ] 查看客户列表功能正常
- [ ] 查看生日客户功能正常
- [ ] 统计数据显示正确

## 版本历史

- **v1.3.6** (2026-02-10): 窗口标题和动态文本英文化
- **v1.3.5** (2026-02-10): 字段标签和视图英文化
- **v1.3.4** (2026-02-10): 多团队支持
- **v1.3.3** (2026-02-10): 访问记录客户过滤

## 技术支持

- **作者**: sander lin
- **网站**: https://www.kian.com.cn
- **版本**: 18.0.1.3.6
- **日期**: 2026-02-10

## 相关文档

- `VERSION_1.3.5_ENGLISH_LABELS.md` - 字段标签英文化
- `VERSION_1.3.6_WINDOW_TITLES.md` - 本文档
- `QUICK_UPGRADE_V1.3.5.md` - 快速升级指南
