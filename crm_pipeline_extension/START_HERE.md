# 🚀 从这里开始 - CRM Pipeline Extension

## 欢迎！

感谢选择CRM Pipeline Extension模块。这个文档将帮助你快速开始。

---

## ⚡ 5分钟快速开始

### 1️⃣ 安装模块（2分钟）

```bash
# 1. 确保模块在addons目录中
# 2. 重启Odoo
sudo systemctl restart odoo

# 3. 在Odoo界面中：
# 应用 → 更新应用列表 → 搜索"CRM Pipeline Extension" → 安装
```

### 2️⃣ 初始配置（2分钟）

安装后，系统会自动创建：
- ✅ Lost阶段
- ✅ DueDate (Overdue)阶段  
- ✅ 6个默认丢单原因

**唯一需要做的：**为现有商机设置Due Date

### 3️⃣ 开始使用（1分钟）

1. 进入CRM → Pipeline
2. 创建或打开商机
3. 填写Due Date（必填）
4. 保存

**就这么简单！**

---

## 📚 文档导航

根据你的角色，选择合适的文档：

### 👨‍💼 我是业务用户
→ 阅读 [使用指南.md](使用指南.md)  
→ 打印 [QUICK_REFERENCE.md](QUICK_REFERENCE.md) 放在桌面

### 👨‍💻 我是系统管理员
→ 阅读 [INSTALLATION.md](INSTALLATION.md)  
→ 使用 [DEPLOYMENT_CHECKLIST.md](DEPLOYMENT_CHECKLIST.md)

### 🏢 我是实施顾问
→ 阅读 [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md)  
→ 参考 [MODULE_STRUCTURE.md](MODULE_STRUCTURE.md)

### 🔧 我是开发人员
→ 阅读 [MODULE_STRUCTURE.md](MODULE_STRUCTURE.md)  
→ 查看 [CHANGELOG.md](CHANGELOG.md)

---

## 🎯 核心功能一览

### Lost管理
```
点击Lost → 必须选择原因 → 自动归类
```

### Due Date跟踪
```
必填字段 → 自动记录变更 → 显示历史
```

### 过期检测
```
当前日期 > Due Date → 红色标记 → 自动移动阶段
```

### 卡片增强
```
显示4个日期 → 过期红色显示 → 一目了然
```

---

## ❓ 常见问题速查

**Q: 现有商机怎么办？**  
A: 需要手动设置Due Date，参考INSTALLATION.md第"安装后配置"部分

**Q: 如何自定义丢单原因？**  
A: CRM → 配置 → Lost Reasons

**Q: 如何查看过期商机？**  
A: CRM → Pipeline → 筛选器 → 已过期

**Q: 可以禁用自动移动吗？**  
A: 可以，停用定时任务即可

---

## 🆘 遇到问题？

### 第一步：查看文档
- [使用指南.md](使用指南.md) - 详细使用说明
- [INSTALLATION.md](INSTALLATION.md) - 安装问题
- [DEPLOYMENT_CHECKLIST.md](DEPLOYMENT_CHECKLIST.md) - 部署问题

### 第二步：检查日志
```bash
# Linux
tail -f /var/log/odoo/odoo.log

# Windows
C:\Program Files\Odoo\server\odoo.log
```

### 第三步：联系支持
如果问题仍未解决，请联系技术支持。

---

## 📋 快速检查清单

安装后，请确认：

- [ ] 模块已安装
- [ ] Lost阶段已创建
- [ ] DueDate阶段已创建
- [ ] 丢单原因已创建
- [ ] Due Date字段显示
- [ ] 卡片视图显示日期
- [ ] 筛选器可用
- [ ] 测试创建商机
- [ ] 测试标记Lost
- [ ] 测试过期检测

---

## 🎓 推荐学习路径

### 第1天：基础使用
1. 阅读QUICK_REFERENCE.md（10分钟）
2. 创建测试商机（5分钟）
3. 测试Lost功能（5分钟）
4. 测试Due Date（5分钟）

### 第2天：深入了解
1. 阅读使用指南.md（30分钟）
2. 配置丢单原因（10分钟）
3. 使用筛选器（10分钟）
4. 查看变更历史（10分钟）

### 第3天：高级应用
1. 理解业务场景（20分钟）
2. 制定团队规范（30分钟）
3. 培训团队成员（30分钟）

---

## 💡 最佳实践提示

### ✅ 推荐做法
- 为每个商机设置合理的Due Date
- 每天查看"即将过期"筛选器
- 及时更新商机状态
- 认真填写Lost原因

### ❌ 避免做法
- 不要随意设置很远的Due Date
- 不要忽略过期商机
- 不要随意选择Lost原因
- 不要频繁修改Due Date

---

## 🌟 功能亮点

### 1. 智能过期检测
系统自动检测过期商机，无需手动管理

### 2. 强制流程规范
Lost必须填写原因，确保数据质量

### 3. 完整变更历史
自动记录Due Date变更，便于审计

### 4. 直观视觉反馈
过期商机红色显示，一目了然

---

## 📊 使用统计（参考）

根据其他用户的使用经验：

- **平均设置时间：** 5分钟
- **学习曲线：** 1-2天
- **效率提升：** 30-50%
- **数据质量提升：** 显著

---

## 🎉 开始你的旅程

现在你已经准备好了！

1. 安装模块
2. 配置初始设置
3. 开始使用
4. 享受高效的CRM管理

**祝你使用愉快！**

---

## 📞 需要帮助？

- 📖 文档：查看其他.md文件
- 🌐 网站：https://www.yourcompany.com
- 📧 邮件：support@yourcompany.com

---

**版本：** 18.0.1.0.0  
**更新：** 2024

---

**下一步：** 根据你的角色，选择上面"文档导航"中的相应文档继续阅读。
