# Social Media Link 字段升级问题快速修复

## 问题描述

升级模块时出现错误：
```
Field "social_media_link" does not exist in model "res.partner"
```

## 原因

模块升级时，新字段没有被正确创建到数据库中。

## 快速解决方案

### 方案 1：完全重启升级（推荐）

1. **完全停止 Odoo 服务**
   ```bash
   # 确保 Odoo 进程完全停止
   ```

2. **使用 --stop-after-init 参数升级**
   ```bash
   python odoo-bin -c odoo.conf -u partner_custom_fields --stop-after-init
   ```

3. **正常启动 Odoo**
   ```bash
   python odoo-bin -c odoo.conf
   ```

### 方案 2：手动添加字段

如果方案 1 不起作用，可以手动在数据库中添加字段：

1. **连接到 PostgreSQL 数据库**
   ```bash
   psql -U odoo -d your_database_name
   ```

2. **执行 SQL 语句**
   ```sql
   ALTER TABLE res_partner ADD COLUMN IF NOT EXISTS social_media_link TEXT;
   ```

3. **退出 PostgreSQL**
   ```sql
   \q
   ```

4. **重启 Odoo 并升级模块**
   ```bash
   python odoo-bin -c odoo.conf -u partner_custom_fields
   ```

### 方案 3：使用修复脚本

1. **编辑 fix_social_media_link_field.py**
   - 修改数据库连接配置（host, port, database, user, password）

2. **运行脚本**
   ```bash
   python fix_social_media_link_field.py
   ```

3. **按照脚本提示操作**

## 验证修复

升级成功后，验证以下内容：

1. 打开任意联系人
2. 添加子级联系人（选择个人类型）
3. 在 Department 字段后面应该看到 Social Media Link 字段
4. 该字段仅在个人类型联系人中显示

## 如果问题仍然存在

请检查以下内容：

1. **确认文件完整性**
   - 检查 `models/partner.py` 文件中是否有 `social_media_link` 字段定义
   - 检查 `models/__init__.py` 是否导入了 partner 模块

2. **检查模块版本**
   - 在 Odoo 应用列表中，Partner Custom Fields 的版本应该是 18.0.2.1.0

3. **查看 Odoo 日志**
   - 启动 Odoo 时添加 `--log-level=debug` 参数
   - 查看是否有其他错误信息

4. **清除缓存**
   - 删除 `__pycache__` 文件夹
   - 重启 Odoo 服务

## 联系支持

如果以上方案都无法解决问题，请提供：
- 完整的错误日志
- Odoo 版本
- 操作系统信息
- 使用的升级命令

---
更新时间: 2026-03-06
