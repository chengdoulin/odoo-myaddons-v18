# Simple Customer Care - Version 1.3.3 Update Summary

## Update Date
2026-02-06

## Version
18.0.1.3.3

## New Feature: Visit Record Customer Filter

### What's New
Added customer filtering to the "Create Visit Record" form to match the existing filtering in "Create Reminder" form.

### Problem Solved
Previously, when creating a visit record from the dashboard, the customer dropdown showed ALL contacts in the system. This made it difficult to find the right customer and could lead to selecting the wrong customer.

### Solution
Now the customer dropdown only shows customers that are assigned to the user's CRM teams, using the same filtering logic as the reminder creation:

- Customers where user is the CRM team leader
- Customers where user is a CRM team member  
- Customers directly assigned to the user as salesperson

### Benefits
1. ✅ **Consistency** - Both forms now use the same filtering logic
2. ✅ **Better UX** - Easier to find relevant customers
3. ✅ **Data Security** - Users only see their assigned customers
4. ✅ **Prevents Errors** - Reduces chance of selecting wrong customers

### Files Modified
- `models/simple_model.py` - Updated `action_create_visit_record()` method
- `views/visit_record_views.xml` - Added domain filter to partner_id field
- `__manifest__.py` - Updated version to 1.3.3

### How to Update
1. Restart Odoo server
2. Go to Apps → Simple Customer Care → Update
3. Test by clicking "✍️ 创建访问记录" from the dashboard

### Expected Result
The customer dropdown will now show only customers assigned to your CRM teams, making it much easier to select the right customer when creating visit records.

---

## Previous Updates in Version 1.3.x

### Version 1.3.2
- Fixed translation file duplicate entries
- Added complete English translations for all UI elements
- Fixed contact form "Customer Care" tab translations

### Version 1.3.0
- Upgraded from individual salesperson to CRM team-based assignment
- Added conditional field display based on customer type
- Removed birthday reminder type
- Added "Create Reminder" quick action to dashboard
- Implemented customer filtering in reminder creation

---

## Complete Feature List

### Dashboard Features
- Real-time statistics (My Customers, Birthday Today, Pending Visits, Pending Reminders)
- Quick actions (My Customers, Birthday Today, Pending Visits, Pending Reminders, Create Reminder, Create Visit Record, Visit Records)
- Fully bilingual (Chinese/English)

### Customer Management
- CRM team-based assignment
- Individual salesperson assignment (fallback)
- Dual permission system (team OR direct assignment)

### Customer Care Tab (Contact Form)
- **For Individual Customers**: Birthday information only
- **For Company Customers**: Visit management, care reminders, visit records

### Reminder Management
- Custom reminders and visit reminders
- Priority levels (Normal, Urgent)
- Status tracking (Pending, Done, Cancelled)
- Filtered by user's CRM teams

### Visit Record Management
- Visit tracking with multiple types (Phone, Door-to-door, Meeting, Email, Other)
- Visit purposes (Regular visit, Sales visit, After-sales service, Birthday wishes, Complaint handling, Other)
- Visit results (Success, Failed, Partially successful, Need to reschedule)
- Automatic last contact time update
- Automatic next visit date calculation
- Filtered by user's CRM teams ✨ NEW

### Translations
- Complete English translations for all UI elements
- Proper PO file format
- No duplicate entries
- HTML-formatted text support