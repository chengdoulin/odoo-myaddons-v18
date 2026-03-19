# Visit Record Customer Filter Update

## Overview
Added customer filtering functionality to the "Create Visit Record" form to match the existing filtering in "Create Reminder" form. Now only customers assigned to the user's CRM teams will be displayed in the customer selection dropdown.

## Changes Made

### 1. Updated `simple_model.py`
**Method**: `action_create_visit_record()`

**Changes**:
- Added logic to retrieve user's CRM teams
- Added team IDs to context for filtering
- Maintains consistency with `action_create_reminder()` method

**Code**:
```python
def action_create_visit_record(self):
    """创建访问记录"""
    user_id = self.env.user.id
    
    # 获取用户所在的CRM团队
    user_teams = self.env['crm.team'].search([
        '|', ('user_id', '=', user_id), ('member_ids', 'in', [user_id])
    ])
    
    context = {
        'default_user_id': user_id,
    }
    
    # 如果用户在团队中，添加团队信息到context
    if user_teams:
        context['user_team_ids'] = user_teams.ids
    
    return {
        'type': 'ir.actions.act_window',
        'name': '创建访问记录',
        'res_model': 'simple.customer.visit.record',
        'view_mode': 'form',
        'target': 'new',
        'context': context,
    }
```

### 2. Updated `visit_record_views.xml`
**View**: `view_visit_record_form`

**Changes**:
- Added domain filter to `partner_id` field
- Added `no_create_edit` option to prevent accidental customer creation
- Filter shows customers where:
  - User is the team leader, OR
  - User is a team member, OR
  - User is directly assigned as salesperson

**Code**:
```xml
<field name="partner_id" 
       options="{'no_create': True, 'no_create_edit': True}"
       domain="['|', '|', ('team_id.user_id', '=', uid), ('team_id.member_ids', 'in', [uid]), ('user_id', '=', uid)]"/>
```

## Filter Logic

The customer filter uses the same logic as the reminder filter:

1. **Team Leader**: `('team_id.user_id', '=', uid)`
   - Shows customers where user is the CRM team leader

2. **Team Member**: `('team_id.member_ids', 'in', [uid])`
   - Shows customers where user is a member of the CRM team

3. **Direct Assignment**: `('user_id', '=', uid)`
   - Shows customers directly assigned to the user

All three conditions are combined with OR logic, so customers matching any condition will be displayed.

## Benefits

1. **Consistency** - Both "Create Reminder" and "Create Visit Record" now use the same filtering logic
2. **Data Security** - Users only see customers they are responsible for
3. **Better UX** - Dropdown shows relevant customers instead of all contacts
4. **Prevents Errors** - Reduces chance of creating records for wrong customers

## Testing Instructions

1. **Restart Odoo** - Restart the Odoo server
2. **Update Module** - Apps → Simple Customer Care → Update
3. **Test Filter**:
   - Go to Customer Care Dashboard
   - Click "✍️ 创建访问记录" (Create Visit Record)
   - Check customer dropdown - should only show customers assigned to your teams
   - Verify you cannot create new customers from this form

## Expected Behavior

### Before Update
- Customer dropdown showed ALL contacts in the system
- Could accidentally select customers not assigned to user
- No filtering based on team assignment

### After Update
- Customer dropdown shows ONLY customers assigned to user's teams
- Includes customers where user is team leader, team member, or direct salesperson
- Cannot create new customers from the dropdown
- Consistent with reminder creation behavior

## Files Modified
- `myaddons/simple_customer_care/models/simple_model.py`
- `myaddons/simple_customer_care/views/visit_record_views.xml`

## Version
- Module Version: 1.3.2
- Update Date: 2026-02-06