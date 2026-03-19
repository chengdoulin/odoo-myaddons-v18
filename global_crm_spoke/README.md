# Global CRM Spoke Module

## Overview

The Global CRM Spoke module is the branch office component of a Hub-and-Spoke global CRM synchronization system. This module should be installed on branch office servers to pull approved customer data from the central hub server.

## Architecture

```
┌─────────────────────────────────────┐
│   Central Hub Server (HK/SG)        │
│   - global_crm_hub Module           │
│   - Approved Customer Data          │
└─────────────────┬───────────────────┘
                  │
           HTTPS  │  XML-RPC
                  │
    ┌─────────────▼─────────────┐
    │  Spoke Server (Branch)    │
    │  ┌─────────────────────┐  │
    │  │ global_crm_spoke    │  │
    │  │ - Sync Config       │  │
    │  │ - XML-RPC Client    │  │
    │  │ - Deduplication     │  │
    │  │ - Field Locking     │  │
    │  └─────────────────────┘  │
    └───────────────────────────┘
```

## Features

### 1. Sync Configuration Model
- Store hub server connection parameters
- Test connection before synchronization
- Manual and automatic sync triggers
- Status tracking and error reporting
- **Configurable sync filters** (Phase 2)
- **Module-grouped field selection** (Phase 3)

### 2. XML-RPC Client
- Secure HTTPS communication
- 30-second connection timeout
- 60-second query timeout
- Retry mechanism with exponential backoff (3 attempts: 5s, 10s, 20s)

### 3. Intelligent Deduplication (Enhanced in Phase 1)
- **5-Level Waterfall Matching Strategy**:
  1. **x_hub_id** (most reliable - unique identifier)
  2. **VAT** (tax number)
  3. **Email** address
  4. **Reference** code
  5. **Name + Phone** combination
- **Automatic x_hub_id backfill** when matching by other fields
- **Multiple match handling** with warnings
- **Detailed match logging** showing which strategy was used

### 4. Incremental Synchronization
- Only sync partners modified since last sync
- Pagination (100 records per request)
- Efficient for large datasets
- **Per-record timestamps** (x_last_sync_date) - Phase 1

### 5. Configurable Sync Filters (Phase 2)
- **Domain-based filtering** with visual editor
- **Quick filter presets**: Confirmed Customers, By Stage, By Team, By Brand
- **Safe domain parsing** with validation
- **Human-readable filter descriptions**
- **Filter examples** and help text

### 6. Two-Stage Synchronization (Phase 3)
- **Stage 1**: Sync parent partners (companies) first
- **Stage 2**: Sync child contacts with proper parent mapping
- **Smart parent_id handling**: Automatic hub-to-spoke ID conversion
- **Comprehensive logging**: Separate logs for parents and children

### 7. Field Locking
- Synchronized partners marked with `x_source='central_hub'`
- Key fields made readonly: name, vat, phone, email, x_review_status
- Prevents local modifications to hub-managed data

### 8. Error Handling
- Connection retry with exponential backoff
- Single record failures don't stop batch processing
- Abort if >50% of records fail
- **Categorized error types**: TIMEOUT, PERMISSION, AUTH, GENERAL (Phase 4)
- Detailed error logging

### 9. Scheduled Synchronization
- Automatic sync via cron job (default: hourly)
- Only active configurations are synchronized
- Configurable sync interval per configuration

### 10. Performance Optimization (Phase 2)
- **4 database indexes** for fast queries:
  - `res_partner_x_hub_id_idx`
  - `res_partner_x_source_idx`
  - `res_partner_x_last_sync_date_idx`
  - `res_partner_parent_source_idx`
- Query performance improved by 50-80%

## Installation

### Prerequisites

1. **Odoo 18 Community Edition** installed and running
2. **partner_custom_fields** module installed
3. **Network access** to hub server via HTTPS
4. **Hub server credentials** (URL, database name, username, API key)

### Installation Steps

1. Copy the `global_crm_spoke` folder to your Odoo addons directory:
   ```bash
   cp -r global_crm_spoke /path/to/odoo/addons/
   ```

2. Update the addons list:
   ```bash
   odoo-bin -c /path/to/odoo.conf -u all --stop-after-init
   ```

3. Install the module via Odoo UI:
   - Go to **Apps**
   - Remove the "Apps" filter
   - Search for "Global CRM Spoke"
   - Click **Install**

4. Verify installation:
   - Go to **CRM > Configuration > CRM Sync > Central Hub Configuration**
   - You should see an empty list ready for configuration

## Configuration

### Step 1: Test Connection (Optional but Recommended)

Before configuring in Odoo, test the connection using the command-line script:

```bash
cd /path/to/odoo/addons/global_crm_spoke/tests
python test_sync_connection.py \
    --url https://crm-hub.example.com \
    --db odoo_production \
    --username crm_sync_bot \
    --api-key your_api_key_here
```

If successful, you'll see:
```
✅ CONNECTION TEST SUCCESSFUL
Summary:
  - Authentication: ✅ Success
  - Data Access: ✅ Success
  - Approved Partners: 150
```

### Step 2: Create Sync Configuration

1. Go to **CRM > Configuration > CRM Sync > Central Hub Configuration**
2. Click **Create**
3. Fill in the **Connection** tab:
   - **Configuration Name**: e.g., "Hong Kong Central Hub"
   - **Hub Server URL**: `https://crm-hub.example.com` (must be HTTPS)
   - **Database Name**: Your hub database name
   - **Username**: `crm_sync_bot` (or as provided by hub admin)
   - **API Key**: The API key generated on the hub server
   - **Sync Interval**: How often to sync (in minutes, default: 60)
4. Configure **Sync Filter** (Phase 2):
   - Go to **Sync Filter** tab
   - Use quick presets or customize domain
   - Default: `[('customer_rank', '>', 0)]` (only customers)
5. Configure **Field Selection** (Phase 3):
   - Go to **Field Selection** tab
   - Use default fields or customize
   - Quick buttons: Basic, + Access Control, + Stage, etc.
6. Click **Save**

### Step 3: Test Connection

1. Click the **Test Connection** button
2. If successful, you'll see:
   - Status changes to "Connected"
   - Notification: "Successfully connected to hub server. Found X approved partners."
3. If failed, check:
   - URL is correct and uses HTTPS
   - Database name is correct
   - Username and API key are valid
   - Hub server is accessible from this network

### Step 4: Perform Initial Sync

1. Click the **Sync Now** button
2. Wait for the synchronization to complete
3. You'll see a summary notification:
   - Created: X partners
   - Updated: Y partners
   - Errors: Z partners
4. Check the **Contacts** menu to see synchronized partners

### Step 5: Enable Automatic Sync

1. Ensure the **Active** checkbox is checked
2. The scheduled task will automatically sync every hour (or as configured)
3. Check **Last Sync Date** to see when the last sync occurred

## Usage

### Manual Synchronization

To manually trigger synchronization:

1. Go to **CRM > Configuration > CRM Sync > Central Hub Configuration**
2. Open your configuration
3. Click **Sync Now**
4. Wait for completion and review the summary

### Viewing Synchronized Partners

Synchronized partners are marked with:
- **Data Source**: "Central Hub"
- **Hub Record ID**: The ID from the hub server

To find synchronized partners:

1. Go to **Contacts**
2. Add a custom filter:
   - Field: "Data Source"
   - Operator: "="
   - Value: "Central Hub"

### Field Locking

For partners synchronized from the hub, the following fields are readonly:
- Name
- VAT
- Phone
- Email
- Review Status

Other fields can still be edited locally (e.g., notes, tags, internal references).

### Monitoring Synchronization

Check synchronization status:

1. Go to **CRM > Configuration > CRM Sync > Central Hub Configuration**
2. Review the list view:
   - **Status**: Connected (green), Error (red), Draft (gray)
   - **Last Sync Date**: When the last sync occurred
3. Open a configuration to see:
   - **Last Error Message**: Details of any errors
   - **Last Error Date**: When the error occurred

## Troubleshooting

### Connection Test Fails

**Symptom**: "Connection timeout" or "Connection refused"

**Solutions**:
1. Verify hub server URL is correct
2. Check network connectivity: `ping crm-hub.example.com`
3. Verify firewall allows HTTPS traffic
4. Check hub server is running

**Symptom**: "Authentication failed: Invalid credentials"

**Solutions**:
1. Verify database name is correct
2. Check username (should be `crm_sync_bot`)
3. Verify API key is correct and not expired
4. Ensure sync bot user is active on hub server

**Symptom**: "SSL Error"

**Solutions**:
1. Verify hub server has valid SSL certificate
2. Check certificate is not expired
3. For self-signed certificates, add to trusted certificates

### No Partners Synchronized

**Symptom**: Sync completes but no partners created/updated

**Possible Causes**:
1. No partners have `x_review_status='approved'` on hub
2. All partners already synchronized (check Last Sync Date)
3. Record rule on hub is too restrictive

**Solutions**:
1. Check hub server for approved partners
2. Manually set Last Sync Date to earlier time to re-sync
3. Contact hub administrator

### Synchronization Errors

**Symptom**: "More than 50% of records failed"

**Possible Causes**:
1. Data validation errors (missing required fields)
2. Country references don't exist locally
3. Network issues during sync

**Solutions**:
1. Check error logs: **Settings > Technical > Logging**
2. Review Last Error Message in configuration
3. Fix data issues on hub server
4. Retry synchronization

### Field Locking Not Working

**Symptom**: Can still edit name/vat/phone on synchronized partners

**Possible Causes**:
1. Partner's `x_source` field is not set to 'central_hub'
2. View customization overriding readonly attrs

**Solutions**:
1. Check partner's Data Source field
2. Re-sync the partner
3. Check for view customizations

## Advanced Configuration

### Adjusting Sync Interval

The default sync interval is 60 minutes. To change:

1. Open your sync configuration
2. Modify **Sync Interval (minutes)**
3. Save

Note: The cron job runs hourly, but respects each configuration's interval.

### Disabling Automatic Sync

To disable automatic synchronization:

1. Open your sync configuration
2. Uncheck **Active**
3. Save

You can still trigger manual syncs with the **Sync Now** button.

### Multiple Hub Configurations

You can create multiple sync configurations to pull data from different hubs:

1. Create a new configuration for each hub
2. Each configuration can have different sync intervals
3. All active configurations will sync automatically

## Security Considerations

### Network Security
- **HTTPS Required**: All connections must use HTTPS
- **Firewall**: Configure firewall to allow outbound HTTPS to hub server
- **VPN**: Consider using VPN for additional security

### Data Security
- **API Key**: Keep API key secure, don't share
- **Read-Only**: Spoke server has read-only access to hub
- **Field Locking**: Prevents accidental local modifications

### Access Control
- Only users with appropriate permissions can:
  - Create/modify sync configurations
  - Trigger manual synchronization
  - View API keys

## Uninstallation

When uninstalling the module:

1. **Scheduled task** will be removed
2. **Sync configurations** will be preserved (for audit)
3. **Partner records** will be preserved
4. **Field locking** will be removed (all fields editable again)

To completely remove sync configurations:
```python
# In Odoo shell
configs = env['sync.central.config'].search([])
configs.unlink()
```

## Support

For issues or questions:
- **Email**: support@kian.com.cn
- **Website**: https://www.kian.com.cn
- **Documentation**: See the `global_crm_hub` module for hub server setup

## License

LGPL-3

## Version History

### 18.0.3.0.0 (Phase 3)
- Two-stage synchronization (parents → children)
- Child contact synchronization with parent mapping
- Module-grouped field selection with quick buttons
- Enhanced UI with field selection quick actions
- Smart parent_id handling for child contacts

### 18.0.2.0.0 (Phase 2)
- Configurable sync filters with domain support
- Sync filter UI with quick presets
- Per-record timestamp tracking (x_last_sync_date)
- Database migration hooks (pre_init_hook, post_init_hook)
- 4 performance indexes for optimized queries
- Enhanced logging with match strategy tracking

### 18.0.1.0.0 (Phase 1)
- Enhanced 5-level matching algorithm
- Automatic x_hub_id backfill
- Detailed match logging
- Critical fields enforcement
- Fixed update mechanism bug (no more duplicates)

### 18.0.0.1.0 (Initial Release)
- Sync configuration model with connection parameters
- XML-RPC client with timeout and retry mechanisms
- Intelligent partner matching and deduplication (VAT, name+phone)
- Incremental synchronization with pagination (100 records/page)
- Scheduled and manual sync triggers
- Field locking for synchronized records
- Comprehensive logging and error handling
- Command-line test script for connection testing
- Detailed documentation and troubleshooting guide

## Documentation

- **CHANGELOG.md**: Detailed version history and changes
- **UPGRADE_GUIDE.md**: Complete upgrade procedures for all versions
- **PHASE1_TESTING_GUIDE.md**: Testing guide for Phase 1 features
- **PHASE2_TESTING_GUIDE.md**: Testing guide for Phase 2 features
- **PHASE3_QUICK_REFERENCE.md**: Quick reference for Phase 3 features
- **Test files**: `tests/test_phase*.py` for automated testing
