# 必填字段配置快速指南

## 快速开始

### 1. 查看预置的必填字段
```
路径：联系人 → 配置 → 必填字段
```
系统已预置常用字段：国家、电话、邮箱、地址、品牌等。

### 2. 配置阶段必填字段
```
路径：联系人 → 配置 → Contact Stages → 选择阶段 → 必填字段页签
```
默认配置：Active 阶段要求填写"国家"字段。

### 3. 添加新的必填字段

#### 步骤 1：创建字段配置
1. 进入：联系人 → 配置 → 必填字段
2. 点击"新建"
3. 填写信息：
   - **字段标签**：用户看到的名称（如"营业执照号"）
   - **技术字段名**：代码中的字段名（如"business_registration_no"）
   - **序号**：显示顺序
   - **描述**：字段说明

#### 步骤 2：关联到阶段
1. 进入：联系人 → 配置 → Contact Stages
2. 选择阶段（如 Active）
3. 切换到"必填字段"页签
4. 添加刚创建的字段

## 常用场景

### 场景 1：为 Active 阶段添加必填字段

**需求**：Active 阶段的联系人必须填写电话和邮箱

**操作**：
1. 进入：联系人 → 配置 → Contact Stages
2. 选择"Active"阶段
3. 在"必填字段"页签中添加：
   - Phone
   - Email

### 场景 2：为 Draft 阶段添加必填字段

**需求**：Draft 阶段只要求填写国家

**操作**：
1. 进入：联系人 → 配置 → Contact Stages
2. 选择"Draft"阶段
3. 在"必填字段"页签中添加：
   - Country

### 场景 3：添加自定义字段为必填

**需求**：partner_custom_fields 新增了"部门"字段，需要设为必填

**操作**：
1. 创建必填字段配置：
   - 字段标签：部门
   - 技术字段名：department_id
   
2. 关联到阶段：
   - 选择 Active 阶段
   - 添加"部门"字段

## 验证效果

### 测试 1：阶段变更验证
1. 创建新联系人
2. 不填写必填字段
3. 尝试改变阶段
4. **结果**：系统提示缺失字段

### 测试 2：审核验证
1. 创建新联系人
2. 不填写必填字段
3. 请求审核并批准
4. **结果**：系统阻止审核通过

## 技术字段名参考

### Odoo 标准字段
| 字段标签 | 技术名称 |
|---------|---------|
| 国家 | country_id |
| 电话 | phone |
| 手机 | mobile |
| 邮箱 | email |
| 街道 | street |
| 街道2 | street2 |
| 城市 | city |
| 省/州 | state_id |
| 邮编 | zip |
| 网站 | website |
| 税号 | vat |

### partner_custom_fields 字段
| 字段标签 | 技术名称 |
|---------|---------|
| 现有服务品牌 | existingbrand_ids |
| 营业执照号 | business_registration_no |
| 开业年份 | open_for_business |
| 市场报价 | market_listed_quote |
| 备用邮箱 | email2 |
| 部门 | department_id |
| 客户痛点 | pain_points |
| 价格期望 | pricing_exp |
| 交货期期望 | lead_time_exp |

## 注意事项

1. **技术字段名必须准确**：必须与 res.partner 模型中的字段名完全一致
2. **Many2many 字段**：如 existingbrand_ids，验证时检查是否有选择项
3. **Boolean 字段**：默认为 False，不适合设为必填
4. **Computed 字段**：计算字段不建议设为必填

## 快速命令

### 查看所有可用字段
```python
# 在 Odoo shell 中执行
partner_fields = env['res.partner'].fields_get()
for field_name, field_info in partner_fields.items():
    print(f"{field_info['string']}: {field_name}")
```

### 批量创建必填字段配置
```python
# 在 Odoo shell 中执行
fields_to_create = [
    {'name': '手机', 'field_name': 'mobile'},
    {'name': '网站', 'field_name': 'website'},
    {'name': '税号', 'field_name': 'vat'},
]

for field_data in fields_to_create:
    env['partner.required.field'].create(field_data)
```

## 故障排除

### 问题 1：字段不生效
**原因**：技术字段名错误
**解决**：检查字段名是否与模型中一致

### 问题 2：无法保存配置
**原因**：权限不足
**解决**：确保有系统管理员权限

### 问题 3：验证不触发
**原因**：字段未关联到阶段
**解决**：检查阶段配置中是否添加了该字段

## 更多信息

详细文档请参考：`REQUIRED_FIELDS_UPGRADE_CN.md`
