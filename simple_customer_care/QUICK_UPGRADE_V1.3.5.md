# Quick Upgrade Guide - Simple Customer Care v1.3.5

## 快速升级指南

### 📋 更新内容
1. ✅ 合并访问方式："电话访问" + "会议" → "Follow-up Call / Online Meeting"
2. ✅ 所有字段标签改为英文显示
3. ✅ 支持通过 Odoo 翻译功能添加中文

### ⚡ 快速升级步骤

#### 1. 备份数据库 (5分钟)
```bash
# 在 Odoo 界面或使用命令行备份数据库
```

#### 2. 重启并升级模块 (2分钟)
1. 重启 Odoo 服务
2. 进入 **应用** 菜单
3. 搜索 "Simple Customer Care"
4. 点击 **升级** 按钮

#### 3. 执行数据迁移 (1分钟)
在 Odoo 后台 -> **技术** -> **Python 代码** 中执行：

```python
# 迁移访问方式数据
visit_records = env['simple.customer.visit.record'].search([
    ('visit_type', 'in', ['phone', 'meeting'])
])

for record in visit_records:
    record.write({'visit_type': 'call_meeting'})

print(f"✓ 已迁移 {len(visit_records)} 条访问记录")
```

#### 4. 验证功能 (2分钟)
- [ ] 打开任意客户的"Customer Care"页签
- [ ] 检查字段标签是否为英文
- [ ] 创建新的访问记录
- [ ] 检查访问方式选项是否正确

### 🎯 主要变更

#### 访问方式选项
**变更前**:
- 电话访问
- 上门拜访
- 邮件沟通
- 会议
- 其他

**变更后**:
- Follow-up Call / Online Meeting (合并了电话和会议)
- In-Person Visit
- Email Communication
- Other

#### 字段标签示例
| 旧标签 | 新标签 |
|--------|--------|
| 客户关怀 | Customer Care |
| 最后联系时间 | Last Contact Date |
| 下次回访日期 | Next Follow-up Date |
| 访问方式 | Visit Type |
| 访问目的 | Visit Purpose |

### 🌐 添加中文翻译（可选）

如果需要中文界面：

1. 进入 **设置** -> **翻译** -> **导入/导出** -> **导出翻译**
2. 选择语言：简体中文 (zh_CN)
3. 选择模块：Simple Customer Care
4. 导出并编辑 PO 文件
5. 重新导入翻译

### ⚠️ 注意事项

1. **必须执行数据迁移脚本**，否则旧的访问记录会显示异常
2. 默认界面为英文，需要中文请添加翻译
3. 升级后通知用户界面语言变更

### 📞 技术支持

如有问题，请联系：
- 作者: sander lin
- 网站: https://www.kian.com.cn

### 📚 详细文档

- `VERSION_1.3.5_ENGLISH_LABELS.md` - 完整更新说明
- `migrate_visit_type_v1.3.5.py` - 数据迁移脚本
