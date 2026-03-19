# Partner Stage 模块升级说明 - v18.0.1.6.7

## 升级日期
2025-02-10

## 主要变更

### 优化公司联系人子联系人验证逻辑

**问题背景：**
- 之前版本中，所有公司类型（is_company=True）的联系人在保存时都必须至少有一个子联系人
- 这导致Odoo多公司功能无法正常使用，因为创建系统公司时也被要求添加子联系人
- 实际业务需求是：只有客户类型的公司才需要这个限制

**解决方案：**
- 修改 `_check_company_has_child_contacts` 方法
- 添加 `is_customer` 字段检查
- 现在只对"是客户"（is_customer=True）的公司类型联系人进行子联系人验证

**影响范围：**
- ✅ 客户公司：仍然必须至少有一个子联系人（保持原有业务逻辑）
- ✅ Odoo系统公司：可以直接创建，无需子联系人（解决多公司问题）
- ✅ 供应商公司：如果不是客户，可以直接创建
- ✅ 其他类型公司：如果不是客户，可以直接创建

## 升级步骤

### 1. 备份数据库
```bash
# 建议在升级前备份数据库
pg_dump your_database > backup_before_upgrade.sql
```

### 2. 更新模块代码
```bash
# 拉取最新代码或复制更新的文件
# 主要修改文件：
# - myaddons/partner_stage/models/res_partner.py
# - myaddons/partner_stage/__manifest__.py
# - myaddons/partner_stage/CHANGELOG.md
```

### 3. 重启Odoo服务
```bash
# 重启Odoo服务以加载新代码
sudo systemctl restart odoo
# 或
./odoo-bin -c your_config.conf
```

### 4. 升级模块
在Odoo界面中：
1. 进入"应用"菜单
2. 移除"应用"过滤器
3. 搜索"Partner Stage"
4. 点击"升级"按钮

### 5. 验证功能

#### 测试场景1：创建客户公司（应该要求子联系人）
1. 进入"联系人"菜单
2. 创建新联系人
3. 勾选"是客户"
4. 选择"公司"类型
5. 尝试保存 → 应该提示需要添加子联系人 ✅

#### 测试场景2：创建Odoo系统公司（应该可以直接保存）
1. 进入"设置" → "用户和公司" → "公司"
2. 创建新公司
3. 不勾选"是客户"
4. 尝试保存 → 应该可以直接保存 ✅

#### 测试场景3：创建供应商公司（应该可以直接保存）
1. 进入"联系人"菜单
2. 创建新联系人
3. 不勾选"是客户"（或只勾选"是供应商"）
4. 选择"公司"类型
5. 尝试保存 → 应该可以直接保存 ✅

## 技术细节

### 修改的代码
```python
def _check_company_has_child_contacts(self):
    """
    验证公司联系人是否至少有一个子联系人
    需求：
    - 只验证主联系人（parent_id 为空）
    - 只验证公司类型（is_company = True）
    - 只验证客户（is_customer = True）  # 新增
    - 子联系人不受此限制
    - 如果用户只能创建公司联系人，则豁免此要求
    """
    # ... 省略部分代码 ...
    
    for partner in self:
        # 跳过子联系人和地址
        if partner.parent_id:
            continue
        
        # 只验证公司类型
        if not partner.is_company:
            continue
        
        # 只验证客户 - 跳过非客户（如Odoo多公司等）
        if not partner.is_customer:  # 新增这个检查
            continue
        
        # 检查是否有子联系人
        if not partner.child_ids:
            raise ValidationError(...)
```

## 兼容性

- ✅ Odoo 18.0 社区版
- ✅ 向后兼容：不影响现有客户数据
- ✅ 数据库迁移：无需数据迁移

## 回滚方案

如果升级后出现问题，可以回滚到之前的版本：

1. 恢复代码到 v18.0.1.6.6
2. 重启Odoo服务
3. 在界面中升级模块

## 支持

如有问题，请联系技术支持团队。
