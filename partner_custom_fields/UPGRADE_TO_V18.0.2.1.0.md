# 升级到 v18.0.2.1.0 指南

## 版本更新内容

本次更新添加了 `Social Media Link` 字段到子级联系人表单中。

### 新增字段
- **字段名**: `social_media_link`
- **字段类型**: Text (多行文本)
- **显示位置**: Department 字段之后
- **显示条件**: 仅对个人类型联系人显示 (company_type != 'company')
- **用途**: 存储联系人的社交媒体资料链接

## 升级步骤

### 方法一：命令行升级（推荐）

1. **停止 Odoo 服务**
   ```bash
   # 如果 Odoo 正在运行，先停止服务
   ```

2. **复制模块文件**
   - 将整个 `partner_custom_fields` 文件夹复制到目标服务器的 addons 目录
   - 确保所有文件都已复制完整

3. **使用 -u 参数重启并升级**
   ```bash
   # Windows 示例
   python odoo-bin -c odoo.conf -u partner_custom_fields --stop-after-init
   
   # 或者不使用 --stop-after-init，直接启动
   python odoo-bin -c odoo.conf -u partner_custom_fields
   ```

4. **正常启动 Odoo**
   ```bash
   python odoo-bin -c odoo.conf
   ```

5. **验证升级**
   - 登录 Odoo
   - 打开任意联系人
   - 添加子级联系人（个人类型）
   - 检查是否在 Department 字段后面看到 Social Media Link 字段

### 方法二：Web 界面升级

1. **停止 Odoo 服务**

2. **复制模块文件**
   - 将整个 `partner_custom_fields` 文件夹复制到目标服务器的 addons 目录

3. **重启 Odoo 服务（不带 -u 参数）**
   ```bash
   python odoo-bin -c odoo.conf
   ```

4. **在 Web 界面升级**
   - 登录 Odoo
   - 进入 应用 (Apps) 菜单
   - 移除 "Apps" 过滤器，显示所有模块
   - 搜索 "Partner Custom Fields"
   - 点击 "升级" 按钮

5. **验证升级**
   - 打开任意联系人
   - 添加子级联系人（个人类型）
   - 检查是否在 Department 字段后面看到 Social Media Link 字段

## 常见问题排查

### 问题 1: 升级后报错 "Field 'social_media_link' does not exist"

**原因**: 模块的 Python 代码没有被正确加载到数据库

**解决方案**:
1. 确保 Odoo 服务已完全停止
2. 使用命令行升级方式：
   ```bash
   python odoo-bin -c odoo.conf -u partner_custom_fields --stop-after-init
   ```
3. 然后正常启动 Odoo：
   ```bash
   python odoo-bin -c odoo.conf
   ```

### 问题 2: 升级后看不到新字段

**原因**: 浏览器缓存或视图缓存

**解决方案**:
1. 清除浏览器缓存（Ctrl + F5）
2. 或者在 Odoo 中：
   - 进入开发者模式
   - 点击 "重新生成资源包"

### 问题 3: 字段在公司类型也显示了

**原因**: 视图配置问题

**解决方案**:
- 检查 `views/partner_views.xml` 文件中的字段定义
- 确保有 `invisible="company_type == 'company'"` 属性

## 数据库直接更新（高级用户）

如果命令行升级仍然失败，可以尝试直接在数据库中添加字段：

```sql
-- 在 PostgreSQL 中执行
ALTER TABLE res_partner ADD COLUMN IF NOT EXISTS social_media_link TEXT;
```

然后在 Odoo 中升级模块。

## 验证清单

升级完成后，请验证以下内容：

- [ ] 模块版本显示为 18.0.2.1.0
- [ ] 打开公司类型联系人，添加子级联系人
- [ ] 在子级联系人表单中，Department 字段后面显示 Social Media Link 字段
- [ ] Social Media Link 字段仅在个人类型联系人中显示
- [ ] Social Media Link 字段在公司类型联系人中不显示
- [ ] 可以在 Social Media Link 字段中输入和保存文本

## 技术支持

如果升级过程中遇到问题，请提供以下信息：
1. Odoo 版本
2. 操作系统
3. 完整的错误日志
4. 使用的升级方法

---
更新日期: 2026-03-06
版本: 18.0.2.1.0
