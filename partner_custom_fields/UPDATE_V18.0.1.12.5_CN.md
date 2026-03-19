# Partner Custom Fields 模块更新说明 - v18.0.1.12.5

## 更新日期
2025-02-10

## 主要变更

### 新增字段：Registered Address (注册地址)

**字段信息：**
- 字段名称：`registered_address`
- 字段类型：Text (多行文本)
- 显示名称：Registered Address (注册地址)
- 位置：在 Business Registration No (商业注册号码) 字段之前
- 显示条件：仅对公司类型 (company_type = 'company') 显示

**用途：**
- 用于存储公司的官方注册地址信息
- 支持多行文本输入，可以完整记录详细的注册地址

**字段顺序：**
在联系人表单的公司信息部分，字段顺序如下：
1. Tax ID (税号)
2. **Registered Address (注册地址)** ← 新增
3. Business Registration No (商业注册号码)
4. Open For Business (开业年份)
5. Years in Operation (经营年限)
6. Market listed and trading quote (上市交易代码)

## 升级步骤

### 1. 备份数据库（可选但推荐）
```bash
pg_dump your_database > backup_before_upgrade.sql
```

### 2. 更新模块代码
确保以下文件已更新：
- `myaddons/partner_custom_fields/models/partner.py`
- `myaddons/partner_custom_fields/views/partner_views.xml`
- `myaddons/partner_custom_fields/i18n/zh_CN.po`
- `myaddons/partner_custom_fields/__manifest__.py`

### 3. 重启Odoo服务
```bash
sudo systemctl restart odoo
# 或
./odoo-bin -c your_config.conf
```

### 4. 升级模块
在Odoo界面中：
1. 进入"应用"菜单
2. 移除"应用"过滤器
3. 搜索"Partner Custom Fields"
4. 点击"升级"按钮

### 5. 验证功能

#### 测试场景1：查看公司类型联系人
1. 进入"联系人"菜单
2. 打开一个公司类型的联系人
3. 在 Tax ID 字段下方应该能看到新的 "Registered Address" 字段
4. 该字段应该在 "Business Registration No" 字段之前

#### 测试场景2：输入注册地址
1. 在 Registered Address 字段中输入多行地址信息
2. 保存联系人
3. 重新打开确认数据已保存

#### 测试场景3：个人类型联系人
1. 打开一个个人类型的联系人
2. Registered Address 字段应该不显示（仅公司类型显示）

## 技术细节

### 模型定义
```python
registered_address = fields.Text(
    string='Registered Address', 
    help='Official registered address of the company'
)
```

### 视图定义
```xml
<field name="registered_address" 
       string="Registered Address" 
       invisible="company_type != 'company'"/>
```

### 中文翻译
- Registered Address → 注册地址
- Official registered address of the company → 公司官方注册地址

## 数据迁移

此次更新不需要数据迁移：
- ✅ 新字段会自动添加到数据库
- ✅ 现有数据不受影响
- ✅ 字段默认为空，可以逐步填写

## 兼容性

- ✅ Odoo 18.0 社区版
- ✅ 向后兼容：不影响现有数据和功能
- ✅ 无需额外依赖

## 使用建议

1. **注册地址 vs 通讯地址**
   - Registered Address：公司的官方注册地址（营业执照上的地址）
   - Address（通讯地址）：实际办公或联系地址
   - 两者可以不同

2. **填写格式建议**
   ```
   示例：
   Room 1234, Building A
   123 Main Street
   Central District
   Hong Kong
   ```

3. **数据完整性**
   - 建议为所有公司类型的客户填写注册地址
   - 有助于合同签订和法律文件准备

## 回滚方案

如果升级后出现问题，可以回滚到之前的版本：

1. 恢复代码到 v18.0.1.12.4
2. 重启Odoo服务
3. 在界面中升级模块

注意：回滚后，已填写的 Registered Address 数据不会丢失，但字段将不再显示在界面上。

## 支持

如有问题，请联系技术支持团队。
