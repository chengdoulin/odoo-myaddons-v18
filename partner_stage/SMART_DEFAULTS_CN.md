# Partner Stage 智能默认值功能说明

## 概述
从版本 18.0.1.3.0 开始，Partner Stage 模块支持根据创建联系人的上下文自动设置"是客户"和"是供应商"字段。

## 功能说明

### 自动勾选"是客户"
当从以下位置创建联系人时，系统会自动勾选"是客户"：

1. **CRM 模块**
   - 从 CRM > 配置 > 客户 菜单创建
   - 从 CRM 线索/商机中创建新联系人
   - 从 CRM 相关的任何界面创建

2. **销售模块**
   - 从 销售 > 客户 菜单创建
   - 从销售订单中创建新客户
   - 从销售相关的任何界面创建

### 自动勾选"是供应商"
当从以下位置创建联系人时，系统会自动勾选"是供应商"：

1. **采购模块**
   - 从 采购 > 配置 > 供应商 菜单创建
   - 从采购订单中创建新供应商
   - 从采购相关的任何界面创建

### 其他位置
从其他位置创建联系人时（如联系人模块的主菜单），不会自动勾选任何字段，保持原有行为。

## 技术实现

### 上下文检测
系统通过检测以下上下文参数来判断创建来源：

#### 客户上下文
```python
# 以下任一条件满足时自动勾选"是客户"
- context.get('default_is_customer')
- context.get('search_default_customer')
- context.get('active_model') in ['crm.lead', 'sale.order']
- context.get('default_opportunity_id')
- context.get('default_lead_id')
```

#### 供应商上下文
```python
# 以下任一条件满足时自动勾选"是供应商"
- context.get('default_is_vendor')
- context.get('search_default_supplier')
- context.get('active_model') == 'purchase.order'
- context.get('default_purchase_id')
```

### 默认值方法
```python
@api.model
def _get_default_is_customer(self):
    """Auto-check 'is_customer' based on context"""
    ctx = self.env.context
    if ctx.get('default_is_customer') or ctx.get('search_default_customer'):
        return True
    active_model = ctx.get('active_model', '')
    if active_model in ['crm.lead', 'sale.order']:
        return True
    return False

@api.model
def _get_default_is_vendor(self):
    """Auto-check 'is_vendor' based on context"""
    ctx = self.env.context
    if ctx.get('default_is_vendor') or ctx.get('search_default_supplier'):
        return True
    active_model = ctx.get('active_model', '')
    if active_model == 'purchase.order':
        return True
    return False
```

## 新增菜单

为了更好地支持这个功能，模块添加了以下菜单项：

### CRM 模块
- **CRM > 配置 > 客户**
  - 显示所有客户
  - 创建时自动勾选"是客户"

### 销售模块
- **销售 > 客户**
  - 显示所有客户
  - 创建时自动勾选"是客户"

### 采购模块
- **采购 > 配置 > 供应商**
  - 显示所有供应商
  - 创建时自动勾选"是供应商"

## 使用场景

### 场景 1: 销售人员创建客户
1. 销售人员进入 **销售 > 客户**
2. 点击"新建"按钮
3. 系统自动勾选"是客户"
4. 销售人员填写其他信息并保存
5. 该联系人可以在销售订单中选择

### 场景 2: 采购人员创建供应商
1. 采购人员进入 **采购 > 配置 > 供应商**
2. 点击"新建"按钮
3. 系统自动勾选"是供应商"
4. 采购人员填写其他信息并保存
5. 该联系人可以在采购订单中选择

### 场景 3: 从销售订单创建客户
1. 创建新的销售订单
2. 在客户字段中输入新客户名称
3. 选择"创建并编辑"
4. 系统自动勾选"是客户"
5. 填写其他信息并保存

### 场景 4: 从采购订单创建供应商
1. 创建新的采购订单
2. 在供应商字段中输入新供应商名称
3. 选择"创建并编辑"
4. 系统自动勾选"是供应商"
5. 填写其他信息并保存

### 场景 5: 从联系人主菜单创建
1. 进入 **联系人** 主菜单
2. 点击"新建"按钮
3. 系统不会自动勾选任何字段
4. 用户可以手动选择"是客户"或"是供应商"

## 用户体验改进

### 改进前
1. 用户从销售模块创建客户
2. 需要手动勾选"是客户"
3. 容易忘记勾选
4. 导致客户无法在销售订单中选择

### 改进后
1. 用户从销售模块创建客户
2. 系统自动勾选"是客户"
3. 用户只需填写其他信息
4. 减少操作步骤，提高效率

## 手动覆盖

即使系统自动勾选了字段，用户仍然可以：
- 取消勾选自动设置的字段
- 同时勾选"是客户"和"是供应商"
- 根据实际情况调整

## 兼容性

### 向后兼容
- 现有的联系人不受影响
- 现有的创建流程继续工作
- 只是添加了智能默认值

### 与其他模块兼容
- 与 `partner_tier_validation` 完全兼容
- 与 `kian_customer_acl` 完全兼容
- 与所有标准 Odoo 模块兼容

## 配置

### 无需配置
此功能开箱即用，无需任何配置。

### 自定义上下文（高级）
如果您有自定义模块需要设置默认值，可以在动作中添加上下文：

```xml
<!-- 自动设置为客户 -->
<record id="custom_action" model="ir.actions.act_window">
    <field name="context">{
        'default_is_customer': True,
    }</field>
</record>

<!-- 自动设置为供应商 -->
<record id="custom_action" model="ir.actions.act_window">
    <field name="context">{
        'default_is_vendor': True,
    }</field>
</record>
```

## 测试

### 测试步骤
1. 从 CRM 创建联系人，验证"是客户"自动勾选
2. 从销售创建联系人，验证"是客户"自动勾选
3. 从采购创建联系人，验证"是供应商"自动勾选
4. 从联系人主菜单创建，验证无自动勾选
5. 从销售订单创建客户，验证"是客户"自动勾选
6. 从采购订单创建供应商，验证"是供应商"自动勾选

### 测试脚本
可以使用以下命令运行测试：
```bash
python test_partner_customer_vendor.py
```

## 故障排除

### 问题 1: 自动勾选不工作
**可能原因**: 
- 浏览器缓存
- 模块未正确升级

**解决方案**:
1. 清除浏览器缓存
2. 重新升级模块: `python odoo-bin -c config/odoo18.conf -d your_db -u partner_stage`
3. 重启 Odoo 服务

### 问题 2: 从某个位置创建时没有自动勾选
**可能原因**:
- 该位置的上下文未正确设置

**解决方案**:
1. 检查该动作的上下文设置
2. 如需要，手动添加 `default_is_customer` 或 `default_is_vendor` 到上下文

## 更新日志

### 版本 18.0.1.3.0 (2024-12-01)
- ✨ 新增智能默认值功能
- ✨ 根据创建上下文自动设置"是客户"或"是供应商"
- ✨ 添加 CRM、销售、采购模块的快捷菜单
- 📝 添加详细文档

## 相关文档

- `CUSTOMER_VENDOR_INTEGRATION_CN.md` - 客户供应商集成说明
- `PARTNER_CUSTOMER_VENDOR_QUICKSTART_CN.md` - 快速指南
- `PARTNER_STAGE_CUSTOMER_VENDOR_SUMMARY_CN.md` - 功能总结

## 反馈

如有任何问题或建议，请联系模块维护者。
