# Partner Stage 必填字段配置功能升级说明

## 版本信息
- **partner_stage**: 18.0.1.3.2 → 18.0.1.4.0
- **partner_tier_validation**: 18.0.1.0.9 → 18.0.1.1.0
- **partner_fields_control**: 18.0.1.0.5 → 18.0.1.1.0

## 功能概述

本次升级为 Partner Stage 模块添加了灵活的必填字段配置功能，允许为不同的联系人阶段配置不同的必填字段要求。

## 主要变更

### 1. 新增功能

#### 1.1 必填字段配置模型 (partner.required.field)
- 新增 `partner.required.field` 模型，用于定义可配置的必填字段
- 支持字段标签、技术名称、序号、描述等属性
- 系统预置了常用字段配置（国家、电话、邮箱、地址等）

#### 1.2 阶段必填字段关联
- 在 `res.partner.stage` 模型中添加 `required_field_ids` 字段
- 支持为每个阶段配置不同的必填字段列表
- 默认为 Active 阶段配置了"国家"字段为必填

#### 1.3 保存时验证
- 在联系人阶段变更时，自动验证目标阶段的必填字段
- 如果必填字段未填写，阻止阶段变更并显示缺失字段列表

#### 1.4 审核时验证
- 在 `partner_tier_validation` 审核通过前，验证 Active 阶段的必填字段
- 如果必填字段未填写，阻止审核通过并显示缺失字段列表

#### 1.5 配置界面
- 新增"必填字段"菜单（联系人 → 配置 → 必填字段）
- 在阶段配置表单中添加"必填字段"页签
- 支持通过界面配置和管理必填字段

### 2. 模块调整

#### 2.1 partner_fields_control 模块
- **移除**：国家字段的硬编码必填验证
- **保留**：财务字段权限控制功能
- **原因**：必填字段验证功能已迁移到 partner_stage 模块，通过配置实现

## 升级步骤

### 1. 升级模块

```bash
# 升级 partner_stage 模块
odoo-bin -u partner_stage -d your_database

# 升级 partner_tier_validation 模块
odoo-bin -u partner_tier_validation -d your_database

# 升级 partner_fields_control 模块
odoo-bin -u partner_fields_control -d your_database
```

### 2. 配置必填字段

1. 进入 **联系人 → 配置 → 必填字段**
2. 查看系统预置的必填字段配置
3. 根据需要添加新的必填字段配置

### 3. 配置阶段必填字段

1. 进入 **联系人 → 配置 → Contact Stages**
2. 选择要配置的阶段（如 Active）
3. 切换到"必填字段"页签
4. 选择该阶段需要的必填字段

## 使用说明

### 添加新的必填字段

当 `partner_custom_fields` 模块添加新字段后，可以通过以下步骤将其设为必填：

1. **创建必填字段配置**
   - 进入：联系人 → 配置 → 必填字段
   - 点击"新建"
   - 填写：
     - 字段标签：显示给用户的名称（如"营业执照号"）
     - 技术字段名：字段的技术名称（如"business_registration_no"）
     - 序号：排序用
     - 描述：字段说明

2. **配置阶段必填字段**
   - 进入：联系人 → 配置 → Contact Stages
   - 选择阶段（如 Active）
   - 在"必填字段"页签中添加刚创建的字段

3. **测试验证**
   - 创建新联系人
   - 尝试将阶段改为 Active
   - 系统会提示必填字段缺失

### 预置的必填字段

系统已预置以下必填字段配置：

| 字段标签 | 技术名称 | 说明 |
|---------|---------|------|
| Country | country_id | 国家/地区 |
| Phone | phone | 电话 |
| Email | email | 邮箱 |
| Street | street | 街道地址 |
| City | city | 城市 |
| Zip | zip | 邮编 |
| Existing Brand Serving | existingbrand_ids | 现有服务品牌 |
| Business Registration No | business_registration_no | 营业执照号 |
| Open For Business | open_for_business | 开业年份 |

### 默认配置

- **Active 阶段**：默认配置了"Country"为必填字段
- 其他阶段：默认无必填字段要求

## 验证场景

### 场景 1：阶段变更验证
1. 创建新联系人（Draft 阶段）
2. 不填写国家字段
3. 尝试手动将阶段改为 Active
4. **预期结果**：系统阻止变更，提示"国家"字段缺失

### 场景 2：审核验证
1. 创建新联系人（Draft 阶段）
2. 不填写国家字段
3. 请求审核
4. 审核人员批准
5. **预期结果**：系统阻止审核通过，提示"国家"字段缺失

### 场景 3：正常流程
1. 创建新联系人（Draft 阶段）
2. 填写所有必填字段（包括国家）
3. 请求审核
4. 审核人员批准
5. **预期结果**：审核通过，阶段自动变更为 Active

## 技术细节

### 数据模型

```python
# partner.required.field
- name: 字段标签
- field_name: 技术字段名
- sequence: 序号
- active: 是否激活
- description: 描述

# res.partner.stage
- required_field_ids: Many2many 关联到 partner.required.field
```

### 验证逻辑

```python
# res.partner._check_required_fields(stage_id)
# 检查指定阶段的必填字段是否已填写
# 返回缺失字段的标签列表

# res.partner.write(vals)
# 阶段变更时调用 _check_required_fields 验证

# res.partner._validate_tier(reviews)
# 审核通过前调用 _check_required_fields 验证
```

## 权限说明

- **系统管理员**：可以创建、修改、删除必填字段配置
- **普通用户**：只能查看必填字段配置
- **Partner Stage Manager**：可以修改阶段配置（包括必填字段）

## 兼容性

- 完全兼容现有的 `partner_custom_fields` 模块
- 完全兼容现有的 `customer_access_control` 模块
- `partner_fields_control` 模块的财务字段权限控制功能不受影响

## 注意事项

1. **升级前备份**：升级前请备份数据库
2. **测试环境验证**：建议先在测试环境验证功能
3. **现有数据**：升级不会影响现有联系人数据
4. **字段名称**：添加必填字段时，技术字段名必须与 `res.partner` 模型中的字段名完全一致

## 常见问题

### Q1: 如何临时禁用某个必填字段？
A: 在"必填字段"配置中，取消勾选"激活"即可。

### Q2: 如何为不同阶段配置不同的必填字段？
A: 在每个阶段的配置中，选择不同的必填字段组合即可。

### Q3: 升级后原有的国家必填验证还生效吗？
A: 是的，升级后 Active 阶段默认配置了国家为必填字段，功能保持一致。

### Q4: 如何添加自定义字段为必填？
A: 参考"使用说明 → 添加新的必填字段"章节。

## 技术支持

如有问题，请联系技术支持团队。
