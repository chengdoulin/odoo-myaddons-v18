# 🔧 Simple Customer Care 数据库字段冲突修复指南

## 🚨 问题描述

升级时出现错误：
```
psycopg2.errors.UndefinedColumn: 错误: 字段 res_partner.salesperson_id 不存在
```

## 🔍 问题原因

1. **翻译文件冲突**：i18n文件中包含了 `salesperson_id` 字段的翻译记录
2. **数据库残留**：数据库中可能存在旧的字段定义记录
3. **字段引用**：Odoo尝试查询一个已被移除的字段

## ✅ 解决方案

### 方案1：使用自动修复脚本（推荐）

```bash
# 停止Odoo服务
sudo systemctl stop odoo

# 运行数据库修复脚本
python myaddons/simple_customer_care/fix_database.py --database your_db_name --config /path/to/odoo.conf

# 重启Odoo服务
sudo systemctl start odoo

# 升级模块
python odoo-bin -u simple_customer_care -d your_database --stop-after-init
```

### 方案2：手动SQL修复

如果自动脚本无法运行，可以手动执行以下SQL：

```sql
-- 1. 检查是否存在 salesperson_id 字段
SELECT column_name 
FROM information_schema.columns 
WHERE table_name = 'res_partner' 
AND column_name = 'salesperson_id';

-- 2. 如果存在，迁移数据到 user_id（仅当 user_id 为空时）
UPDATE res_partner 
SET user_id = salesperson_id 
WHERE user_id IS NULL 
AND salesperson_id IS NOT NULL;

-- 3. 删除 salesperson_id 字段
ALTER TABLE res_partner DROP COLUMN IF EXISTS salesperson_id;

-- 4. 清理字段定义记录
DELETE FROM ir_model_fields 
WHERE model = 'res.partner' 
AND name = 'salesperson_id'
AND module = 'simple_customer_care';

-- 5. 清理翻译记录
DELETE FROM ir_translation 
WHERE name LIKE '%salesperson_id%' 
AND module = 'simple_customer_care';
```

### 方案3：重新安装模块

如果以上方案都不行，可以考虑重新安装：

```bash
# 1. 卸载模块
python odoo-bin -d your_database --uninstall simple_customer_care --stop-after-init

# 2. 清理残留数据
# 手动删除相关表和记录

# 3. 重新安装
python odoo-bin -d your_database --install simple_customer_care --stop-after-init
```

## 🔧 修复脚本说明

### fix_database.py 功能
- ✅ 自动检测 `salesperson_id` 字段
- ✅ 安全迁移数据到 `user_id` 字段
- ✅ 清理字段定义和翻译记录
- ✅ 支持Odoo配置文件读取
- ✅ 包含安全确认机制

### 迁移脚本功能
- `pre-migrate.py`：升级前清理冲突字段
- `post-migrate.py`：升级后确保数据一致性

## 📋 修复验证

修复完成后，验证以下内容：

### 1. 数据库结构检查
```sql
-- 确认 salesperson_id 字段已删除
SELECT column_name 
FROM information_schema.columns 
WHERE table_name = 'res_partner' 
AND column_name = 'salesperson_id';
-- 应该返回空结果

-- 确认 user_id 字段存在且有数据
SELECT COUNT(*) 
FROM res_partner 
WHERE user_id IS NOT NULL;
```

### 2. 模块升级测试
```bash
# 测试升级
python odoo-bin -u simple_customer_care -d your_database --stop-after-init --log-level=info
```

### 3. 功能验证
- [ ] 客户关怀仪表板正常显示
- [ ] 客户表单中的"客户关怀"页签正常
- [ ] CRM团队分配功能正常
- [ ] 统计数据正确显示

## 🚨 注意事项

### 升级前必做
1. **备份数据库**：`pg_dump your_database > backup.sql`
2. **停止Odoo服务**：避免数据冲突
3. **测试环境验证**：先在测试环境执行

### 数据安全
- 脚本只在 `user_id` 为空时才迁移数据
- 不会覆盖现有的 `user_id` 值
- 所有操作都在事务中执行

### 回滚方案
如果修复失败，可以：
1. 恢复数据库备份
2. 检查错误日志
3. 联系技术支持

## 🔄 升级流程

### 完整升级流程
```bash
# 1. 备份数据库
pg_dump your_database > backup_$(date +%Y%m%d_%H%M%S).sql

# 2. 停止Odoo服务
sudo systemctl stop odoo

# 3. 运行修复脚本
python myaddons/simple_customer_care/fix_database.py -d your_database -c /etc/odoo/odoo.conf

# 4. 重启Odoo服务
sudo systemctl start odoo

# 5. 升级模块
python odoo-bin -u simple_customer_care -d your_database --stop-after-init

# 6. 验证功能
# 登录系统测试各项功能
```

## 📞 技术支持

如果遇到问题，请提供：
1. 完整的错误日志
2. 数据库版本信息
3. Odoo版本信息
4. 执行的具体步骤

联系方式：
- 开发者：Sander Lin
- 技术支持：Kian Company
- 网站：https://www.kian.com.cn

---

**🎯 按照此指南操作，应该能够成功解决字段冲突问题！**