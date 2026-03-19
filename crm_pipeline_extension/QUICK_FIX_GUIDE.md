# 快速修复指南 - 安装错误

## ✅ 问题已修复！（v18.0.1.0.2）

如果你之前遇到了以下任一错误：

### 错误1：权限组ID错误
```
No matching record found for external id 'crm.group_crm_user' in field 'Group'
No matching record found for external id 'crm.group_crm_manager' in field 'Group'
```

### 错误2：定时任务XML解析错误
```
odoo.tools.convert.ParseError: while parsing file:
.../data/ir_cron_data.xml:6, somewhere inside
<record id="ir_cron_check_overdue_leads" model="ir.cron">
```

**好消息：这些问题都已经修复！**

---

## 🚀 现在可以直接安装

### 方法1：通过Odoo界面（推荐）

1. **如果之前安装失败，先清理**
   - 不需要特别操作，直接重新安装即可

2. **重新安装模块**
   ```
   应用 → 更新应用列表 → 搜索"CRM Pipeline Extension" → 安装
   ```

3. **验证安装成功**
   - 进入 CRM → 配置 → Stages
   - 应该能看到"Lost"和"DueDate (Overdue)"阶段
   - 进入 设置 → 技术 → 自动化 → 计划任务
   - 搜索"CRM: Check Overdue Leads"，应该存在且激活

### 方法2：通过命令行

```bash
# 安装模块
./odoo-bin -d your_database -i crm_pipeline_extension --stop-after-init

# 重启Odoo
sudo systemctl restart odoo
```

---

## 🔍 修复了什么？

### 修复1：权限配置（v18.0.1.0.1）

**security/ir.model.access.csv**

修改前：
```csv
access_crm_stage_user,crm.stage.user,crm.model_crm_stage,crm.group_crm_user,1,1,1,0
access_crm_stage_manager,crm.stage.manager,crm.model_crm_stage,crm.group_crm_manager,1,1,1,1
```

修改后：
```csv
access_crm_stage_user,crm.stage.user,crm.model_crm_stage,sales_team.group_sale_salesman,1,1,1,0
access_crm_stage_manager,crm.stage.manager,crm.model_crm_stage,sales_team.group_sale_manager,1,1,1,1
```

### 修复2：定时任务配置（v18.0.1.0.3）

**改用Python钩子创建定时任务**

不再使用XML文件，而是在模块安装后通过Python代码创建：

1. ✅ 新增 `hooks.py` 文件
2. ✅ 使用 `post_init_hook` 在安装后创建定时任务
3. ✅ 避免XML解析错误
4. ✅ 更可靠和灵活

**优势：**
- 即使定时任务创建失败，也不影响模块安装
- 可以稍后手动创建定时任务
- 更容易维护和调试

---

## 📋 安装后检查清单

安装成功后，请确认：

- [ ] 模块状态为"已安装"
- [ ] Lost阶段已创建
- [ ] DueDate (Overdue)阶段已创建
- [ ] 6个默认丢单原因已创建
- [ ] Due Date字段在商机表单中显示
- [ ] 卡片视图显示日期信息
- [ ] 筛选器"已过期"和"即将过期"可用
- [ ] 定时任务"CRM: Check Overdue Leads"已创建且激活

---

## 🎉 开始使用

安装成功后：

1. **阅读快速指南**
   - 查看 [START_HERE.md](START_HERE.md)

2. **配置初始设置**
   - 为现有商机设置Due Date
   - 自定义丢单原因（可选）

3. **开始使用**
   - 创建新商机
   - 测试Lost功能
   - 测试过期检测

---

## ❓ 还有问题？

### 如果安装仍然失败

1. **检查依赖**
   - 确保crm模块已安装
   - 确保sales_team模块已安装

2. **查看日志**
   ```bash
   # Linux
   tail -f /var/log/odoo/odoo.log
   
   # Windows
   查看 C:\Program Files\Odoo\server\odoo.log
   ```

3. **清除缓存**
   - 重启Odoo服务
   - 清除浏览器缓存

4. **查看详细文档**
   - [BUGFIX_v1.0.1.md](BUGFIX_v1.0.1.md) - 权限修复说明
   - [BUGFIX_v1.0.2.md](BUGFIX_v1.0.2.md) - 定时任务修复说明
   - [INSTALLATION.md](INSTALLATION.md) - 完整安装指南

---

## 📞 需要帮助？

如果问题仍未解决：
- 📖 查看 [INSTALLATION.md](INSTALLATION.md) 的故障排除部分
- 📧 联系技术支持

---

## 📝 版本历史

| 版本 | 日期 | 修复内容 |
|------|------|----------|
| 18.0.1.0.0 | 2024 | 初始版本 |
| 18.0.1.0.1 | 2024 | 修复权限组ID错误 |
| 18.0.1.0.2 | 2024 | 修复定时任务配置错误 |

---

**当前版本**: 18.0.1.0.2 (Bug Fix)  
**修复日期**: 2024  
**状态**: ✅ 已修复，可以正常安装
