# -*- coding: utf-8 -*-

import logging
import time
import socket
import ssl
import xmlrpc.client
from typing import Tuple, List, Dict, Any, Optional

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError, UserError

_logger = logging.getLogger(__name__)


# Module Field Mapping (Phase 3)
MODULE_FIELD_MAPPING = {
    'base': [
        'name', 'vat', 'phone', 'email', 'mobile',
        'street', 'street2', 'city', 'zip',
        'country_id', 'state_id', 'website', 'comment', 'ref',
        'customer_rank', 'supplier_rank', 'is_company', 'company_type',
        'parent_id', 'user_id', 'function', 'title',
    ],
    'customer_access_control': [
        'is_restricted', 'team_ids',
    ],
    'partner_stage': [
        'stage_id',
    ],
    'partner_tier_validation': [
        'validated', 'review_ids', 'reviewer_ids',
        'can_review', 'has_comment', 'need_validation',
        'rejected', 'validated_date',
    ],
    'brand_series': [
        # Note: existingbrand_ids is Many2many and not supported by sync
        # These fields may not exist in all installations
    ],
}


class SyncCentralConfig(models.Model):
    """
    Configuration model for synchronizing with central CRM hub server.
    
    This model stores connection parameters and provides methods for:
    - Testing connection to hub server
    - Manual synchronization trigger
    - Automatic scheduled synchronization
    - Partner data matching and deduplication
    """
    
    _name = 'sync.central.config'
    _description = 'Central CRM Synchronization Configuration'
    _order = 'name'
    
    # ========== Fields ==========
    
    name = fields.Char(
        string='Configuration Name',
        required=True,
        help='Descriptive name for this sync configuration (e.g., "Hong Kong Hub")'
    )
    
    url = fields.Char(
        string='Hub Server URL',
        required=True,
        help='Full URL of the hub server (must start with https://)'
    )
    
    db_name = fields.Char(
        string='Database Name',
        required=True,
        help='Name of the database on the hub server'
    )
    
    username = fields.Char(
        string='Username',
        required=True,
        default='crm_sync_bot',
        help='Username for authentication (typically crm_sync_bot)'
    )
    
    api_key = fields.Char(
        string='API Key',
        required=True,
        help='API access token for authentication'
    )
    
    active = fields.Boolean(
        string='Active',
        default=True,
        help='If unchecked, this configuration will be skipped during scheduled synchronization'
    )
    
    sync_interval = fields.Integer(
        string='Sync Interval (minutes)',
        default=60,
        help='How often to synchronize data (in minutes)'
    )
    
    last_sync_date = fields.Datetime(
        string='Last Sync Date',
        readonly=True,
        help='Timestamp of the last successful synchronization'
    )
    
    status = fields.Selection(
        [
            ('draft', 'Draft'),
            ('connected', 'Connected'),
            ('error', 'Error'),
        ],
        string='Status',
        default='draft',
        readonly=True,
        help='Current connection status'
    )
    
    last_error_message = fields.Text(
        string='Last Error Message',
        readonly=True,
        help='Details of the last error encountered'
    )
    
    last_error_date = fields.Datetime(
        string='Last Error Date',
        readonly=True,
        help='Timestamp of the last error'
    )
    
    # Field Mapping Configuration
    sync_field_ids = fields.Many2many(
        'ir.model.fields',
        'sync_config_field_rel',
        'config_id',
        'field_id',
        string='Fields to Sync',
        domain="[('model', '=', 'res.partner'), ('store', '=', True), ('name', 'not in', ['id', 'create_date', 'create_uid', 'write_date', 'write_uid', '__last_update', 'display_name'])]",
        help='Select which fields to synchronize from hub server. Leave empty to use default fields.'
    )
    
    use_default_fields = fields.Boolean(
        string='Use Default Fields',
        default=True,
        help='If checked, use the default recommended field list. Uncheck to customize.'
    )
    
    # Sync Filter Configuration (Phase 2)
    sync_filter_domain = fields.Text(
        string='Sync Filter Domain',
        default="[('customer_rank', '>', 0)]",
        help='Domain filter to apply when fetching partners from hub. Example: [(\'customer_rank\', \'>\', 0)]'
    )
    
    sync_filter_display = fields.Text(
        string='Filter Description',
        compute='_compute_sync_filter_display',
        store=False,
        help='Human-readable description of the sync filter'
    )
    
    force_full_sync = fields.Boolean(
        string='Force Full Sync',
        default=False,
        help='If checked, next sync will ignore last_sync_date and sync all matching records. '
             'This will be automatically unchecked after sync completes.'
    )
    
    # ========== SQL Constraints ==========
    
    _sql_constraints = [
        ('unique_name', 'UNIQUE(name)', 'Configuration name must be unique'),
        ('check_sync_interval', 'CHECK(sync_interval > 0)', 'Sync interval must be positive'),
    ]
    
    # ========== Validation ==========
    
    @api.constrains('url')
    def _check_url_https(self):
        """Ensure URL uses HTTPS protocol (relaxed for development)."""
        for record in self:
            if record.url:
                if not (record.url.startswith('https://') or record.url.startswith('http://')):
                    raise ValidationError(_('Hub server URL must start with http:// or https://'))
                # Warn if using HTTP in production
                if record.url.startswith('http://') and not self.env.context.get('skip_https_warning'):
                    _logger.warning(f"[SECURITY] Using HTTP connection for {record.name}. Use HTTPS in production!")
    
    def _get_sync_fields(self):
        """
        Get list of fields to synchronize.
        
        Returns:
            list: Field names to fetch from hub server
        """
        self.ensure_one()
        
        # Critical fields that must always be included
        critical_fields = ['id', 'name', 'write_date']
        
        # Default fields - Basic Odoo fields
        default_fields = [
            # Core fields (including critical fields)
            'id', 'name', 'vat', 'phone', 'email', 'mobile',
            'street', 'street2', 'city', 'zip', 
            'country_id', 'state_id',
            'website', 'comment', 'ref',
            'state', 'write_date',
            'customer_rank', 'supplier_rank',
            'is_company', 'company_type',
            
            # Note: The following fields are from custom modules
            # They will be automatically filtered out if not available on Hub server
            
            # Custom module fields - customer_access_control
            'is_restricted', 'team_ids',
            
            # Custom module fields - partner_stage
            'stage_id',
            
            # Custom module fields - partner_tier_validation
            'validated', 'review_ids', 'reviewer_ids',
            'can_review', 'has_comment', 'need_validation',
            'rejected', 'validated_date',
            
            # Note: brand_series fields (existingbrand_ids) are Many2many and not supported
            # Note: x_series_id field may not exist in all installations
            
            # Other common custom fields
            'x_registration_address', 'x_source', 'x_hub_id',
        ]
        
        # Fields that typically require special permissions (excluded by default)
        restricted_fields = [
            'credit_limit',      # Requires Accounting permissions
            'employee_ids',      # Requires HR permissions
            'property_account_receivable_id',  # Accounting
            'property_account_payable_id',     # Accounting
            'property_payment_term_id',        # Accounting
            'property_supplier_payment_term_id',  # Accounting
        ]
        
        if self.use_default_fields or not self.sync_field_ids:
            return default_fields
        
        # Use custom selected fields, but always include critical fields
        selected_fields = self.sync_field_ids.mapped('name')
        custom_fields = list(set(critical_fields + selected_fields))
        
        # Filter out restricted fields and warn user
        for field_name in selected_fields:
            if field_name in restricted_fields:
                _logger.warning(
                    f"[SYNC CONFIG] Field '{field_name}' may require special permissions. "
                    f"Ensure sync bot user has appropriate access rights."
                )
            custom_fields.append(field_name)
        
        # Remove duplicates and return
        return list(set(custom_fields))
    
    # ========== Sync Filter Methods (Phase 2) ==========
    
    @api.depends('sync_filter_domain')
    def _compute_sync_filter_display(self):
        """Compute human-readable description of sync filter."""
        for record in self:
            try:
                record.sync_filter_display = record._pretty_print_filter()
            except Exception as e:
                record.sync_filter_display = f"Invalid filter: {str(e)}"
    
    def _parse_sync_filter(self):
        """
        Parse and validate sync filter domain.
        
        Returns:
            list: Parsed domain as list of tuples
            
        Raises:
            ValidationError: If domain is invalid
        """
        self.ensure_one()
        
        if not self.sync_filter_domain or self.sync_filter_domain.strip() == '':
            return []
        
        try:
            # Use safe_eval to parse domain string
            from odoo.tools.safe_eval import safe_eval
            domain = safe_eval(self.sync_filter_domain.strip())
            
            # Validate domain structure
            if not isinstance(domain, list):
                raise ValidationError(_('Domain must be a list'))
            
            # Limit domain length to prevent DoS
            if len(str(domain)) > 1000:
                raise ValidationError(_('Domain is too long (max 1000 characters)'))
            
            # Validate each clause
            allowed_operators = ['=', '!=', '>', '<', '>=', '<=', 'in', 'not in', 'like', 'ilike', '=like', '=ilike']
            for clause in domain:
                if isinstance(clause, (list, tuple)) and len(clause) == 3:
                    field, operator, value = clause
                    if operator not in allowed_operators:
                        raise ValidationError(_(f'Operator "{operator}" is not allowed'))
                elif clause not in ['&', '|', '!']:
                    # Allow logical operators
                    pass
            
            return domain
            
        except Exception as e:
            raise ValidationError(_(f'Invalid domain syntax: {str(e)}'))
    
    def _pretty_print_filter(self):
        """
        Convert domain to human-readable text.
        
        Returns:
            str: Human-readable filter description
        """
        self.ensure_one()
        
        if not self.sync_filter_domain or self.sync_filter_domain.strip() == '':
            return 'No filter (sync all partners)'
        
        try:
            domain = self._parse_sync_filter()
            if not domain:
                return 'No filter (sync all partners)'
            
            # Operator translations
            operator_map = {
                '=': 'equals',
                '!=': 'not equals',
                '>': 'greater than',
                '<': 'less than',
                '>=': 'greater or equal',
                '<=': 'less or equal',
                'in': 'in',
                'not in': 'not in',
                'like': 'contains',
                'ilike': 'contains (case-insensitive)',
            }
            
            parts = []
            for clause in domain:
                if isinstance(clause, (list, tuple)) and len(clause) == 3:
                    field, operator, value = clause
                    op_text = operator_map.get(operator, operator)
                    parts.append(f"{field} {op_text} {value}")
                elif clause == '&':
                    parts.append('AND')
                elif clause == '|':
                    parts.append('OR')
                elif clause == '!':
                    parts.append('NOT')
            
            return ' '.join(parts)
            
        except Exception as e:
            return f'Invalid filter: {str(e)}'
    
    def action_set_filter_confirmed_customers(self):
        """Set filter to sync only confirmed customers."""
        self.ensure_one()
        self.sync_filter_domain = "[('customer_rank', '>', 0)]"
        return {'type': 'ir.actions.client', 'tag': 'display_notification',
                'params': {'message': 'Filter set to: Confirmed Customers Only', 'type': 'success'}}
    
    def action_set_filter_by_stage(self):
        """Set filter to sync partners by stage."""
        self.ensure_one()
        self.sync_filter_domain = "[('stage_id', '!=', False)]"
        return {'type': 'ir.actions.client', 'tag': 'display_notification',
                'params': {'message': 'Filter set to: Partners with Stage', 'type': 'success'}}
    
    def action_set_filter_by_team(self):
        """Set filter to sync partners by team."""
        self.ensure_one()
        self.sync_filter_domain = "[('team_ids', '!=', False)]"
        return {'type': 'ir.actions.client', 'tag': 'display_notification',
                'params': {'message': 'Filter set to: Partners with Team Assignment', 'type': 'success'}}
    
    def action_set_filter_by_brand(self):
        """Set filter to sync partners by brand."""
        self.ensure_one()
        self.sync_filter_domain = "[('existingbrand_ids', '!=', False)]"
        return {'type': 'ir.actions.client', 'tag': 'display_notification',
                'params': {'message': 'Filter set to: Partners with Brand', 'type': 'success'}}
    
    # ========== Module Field Selection Methods (Phase 3) ==========
    
    def _get_field_module(self, field_name: str) -> str:
        """
        Get module name for a field.
        
        Args:
            field_name: Field name to lookup
            
        Returns:
            Module key or 'other'
        """
        for module_key, field_list in MODULE_FIELD_MAPPING.items():
            if field_name in field_list:
                return module_key
        return 'other'
    
    def _get_module_display_name(self, module_key: str) -> str:
        """
        Get user-friendly module display name.
        
        Args:
            module_key: Module key from MODULE_FIELD_MAPPING
            
        Returns:
            Display name
        """
        display_names = {
            'base': 'Basic Odoo Fields',
            'customer_access_control': 'Customer Access Control',
            'partner_stage': 'Partner Stage',
            'partner_tier_validation': 'Tier Validation',
            'brand_series': 'Brand & Series',
            'other': 'Other Fields',
        }
        return display_names.get(module_key, module_key)
    
    def action_select_basic_fields(self):
        """Select basic Odoo fields."""
        self.ensure_one()
        field_names = MODULE_FIELD_MAPPING.get('base', [])
        fields_to_select = self.env['ir.model.fields'].search([
            ('model', '=', 'res.partner'),
            ('name', 'in', field_names),
            ('store', '=', True),
        ])
        self.sync_field_ids = [(6, 0, fields_to_select.ids)]
        return {'type': 'ir.actions.client', 'tag': 'display_notification',
                'params': {'message': f'Selected {len(fields_to_select)} basic fields', 'type': 'success'}}
    
    def action_select_access_control_fields(self):
        """Select customer access control fields."""
        self.ensure_one()
        field_names = MODULE_FIELD_MAPPING.get('customer_access_control', [])
        fields_to_select = self.env['ir.model.fields'].search([
            ('model', '=', 'res.partner'),
            ('name', 'in', field_names),
            ('store', '=', True),
        ])
        self.sync_field_ids = [(4, fid) for fid in fields_to_select.ids]  # Add to existing
        return {'type': 'ir.actions.client', 'tag': 'display_notification',
                'params': {'message': f'Added {len(fields_to_select)} access control fields', 'type': 'success'}}
    
    def action_select_stage_fields(self):
        """Select partner stage fields."""
        self.ensure_one()
        field_names = MODULE_FIELD_MAPPING.get('partner_stage', [])
        fields_to_select = self.env['ir.model.fields'].search([
            ('model', '=', 'res.partner'),
            ('name', 'in', field_names),
            ('store', '=', True),
        ])
        self.sync_field_ids = [(4, fid) for fid in fields_to_select.ids]  # Add to existing
        return {'type': 'ir.actions.client', 'tag': 'display_notification',
                'params': {'message': f'Added {len(fields_to_select)} stage fields', 'type': 'success'}}
    
    def action_select_validation_fields(self):
        """Select tier validation fields."""
        self.ensure_one()
        field_names = MODULE_FIELD_MAPPING.get('partner_tier_validation', [])
        fields_to_select = self.env['ir.model.fields'].search([
            ('model', '=', 'res.partner'),
            ('name', 'in', field_names),
            ('store', '=', True),
        ])
        self.sync_field_ids = [(4, fid) for fid in fields_to_select.ids]  # Add to existing
        return {'type': 'ir.actions.client', 'tag': 'display_notification',
                'params': {'message': f'Added {len(fields_to_select)} validation fields', 'type': 'success'}}
    
    def action_select_brand_fields(self):
        """Select brand & series fields."""
        self.ensure_one()
        field_names = MODULE_FIELD_MAPPING.get('brand_series', [])
        fields_to_select = self.env['ir.model.fields'].search([
            ('model', '=', 'res.partner'),
            ('name', 'in', field_names),
            ('store', '=', True),
        ])
        self.sync_field_ids = [(4, fid) for fid in fields_to_select.ids]  # Add to existing
        return {'type': 'ir.actions.client', 'tag': 'display_notification',
                'params': {'message': f'Added {len(fields_to_select)} brand fields', 'type': 'success'}}
    
    def action_select_all_fields(self):
        """Select all available fields from all modules."""
        self.ensure_one()
        all_field_names = []
        for field_list in MODULE_FIELD_MAPPING.values():
            all_field_names.extend(field_list)
        
        fields_to_select = self.env['ir.model.fields'].search([
            ('model', '=', 'res.partner'),
            ('name', 'in', all_field_names),
            ('store', '=', True),
        ])
        self.sync_field_ids = [(6, 0, fields_to_select.ids)]
        return {'type': 'ir.actions.client', 'tag': 'display_notification',
                'params': {'message': f'Selected all {len(fields_to_select)} fields', 'type': 'success'}}
    
    # ========== Connection Methods ==========
    
    def _handle_sync_failure(self, error: Exception, error_type: str = 'GENERAL'):
        """
        Handle sync failure with categorized error types (Phase 4).
        
        Args:
            error: Exception that occurred
            error_type: Type of error (TIMEOUT, PERMISSION, AUTH, GENERAL)
        """
        self.ensure_one()
        
        error_msg = str(error)
        error_details = {
            'TIMEOUT': 'Connection or query timeout. Check network connectivity and hub server status.',
            'PERMISSION': 'Permission denied. Verify sync bot user has required access rights.',
            'AUTH': 'Authentication failed. Check username and API key.',
            'GENERAL': 'Unexpected error occurred during synchronization.',
        }
        
        detailed_msg = f"[{error_type}] {error_details.get(error_type, error_details['GENERAL'])}\nError: {error_msg}"
        
        _logger.error(f"[SYNC FAILURE] Config: {self.name}, Type: {error_type}, Error: {error_msg}")
        
        self.write({
            'status': 'error',
            'last_error_message': detailed_msg,
            'last_error_date': fields.Datetime.now(),
        })
    
    def action_test_connection(self):
        """
        Test connection to hub server.
        
        This method:
        1. Validates connection parameters
        2. Attempts to connect and authenticate
        3. Updates status field based on result
        4. Displays success/error message to user
        """
        self.ensure_one()
        
        try:
            _logger.info(f"[TEST CONNECTION] Testing connection to {self.name}")
            
            # Attempt connection
            uid, models = self._connect_to_hub()
            
            # Test a simple query
            partner_count = models.execute_kw(
                self.db_name, uid, self.api_key,
                'res.partner', 'search_count',
                [[('state', '=', 'confirmed')]]
            )
            
            # Update status
            self.write({
                'status': 'connected',
                'last_error_message': False,
                'last_error_date': False,
            })
            
            _logger.info(f"[TEST CONNECTION] Success - Found {partner_count} approved partners")
            
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': _('Connection Successful'),
                    'message': _('Successfully connected to hub server. Found %d approved partners.') % partner_count,
                    'type': 'success',
                    'sticky': False,
                }
            }
            
        except Exception as e:
            error_msg = str(e)
            _logger.error(f"[TEST CONNECTION] Failed: {error_msg}")
            
            self.write({
                'status': 'error',
                'last_error_message': error_msg,
                'last_error_date': fields.Datetime.now(),
            })
            
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': _('Connection Failed'),
                    'message': error_msg,
                    'type': 'danger',
                    'sticky': True,
                }
            }
    
    def _connect_to_hub(self) -> Tuple[int, Any]:
        """
        Establish XML-RPC connection to hub server.
        
        Returns:
            Tuple of (uid, models) where:
            - uid: User ID from authentication
            - models: XML-RPC ServerProxy for object endpoint
            
        Raises:
            ValidationError: If connection or authentication fails
        """
        self.ensure_one()
        
        # Validate URL
        if not (self.url.startswith('https://') or self.url.startswith('http://')):
            raise ValidationError(_('Hub URL must start with http:// or https://'))
        
        try:
            # Create SSL context for HTTPS, or None for HTTP
            is_https = self.url.startswith('https://')
            
            if not is_https:
                _logger.warning(f"[SECURITY] Using insecure HTTP connection to {self.url}")
            
            # Create transport with timeout
            if is_https:
                context = ssl.create_default_context()
                transport = xmlrpc.client.SafeTransport(context=context)
            else:
                transport = xmlrpc.client.Transport()
            
            # Connect to common endpoint for authentication
            common = xmlrpc.client.ServerProxy(
                f'{self.url}/xmlrpc/2/common',
                transport=transport
            )
            
            _logger.debug(f"[CONNECT] Authenticating as {self.username}")
            
            # Authenticate
            uid = common.authenticate(
                self.db_name,
                self.username,
                self.api_key,
                {}
            )
            
            if not uid:
                raise ValidationError(_('Authentication failed: Invalid credentials'))
            
            _logger.debug(f"[CONNECT] Authentication successful (UID: {uid})")
            
            # Connect to object endpoint for data operations
            # Reuse the same transport
            if is_https:
                transport = xmlrpc.client.SafeTransport(context=context)
            else:
                transport = xmlrpc.client.Transport()
                
            models = xmlrpc.client.ServerProxy(
                f'{self.url}/xmlrpc/2/object',
                transport=transport
            )
            
            return uid, models
            
        except socket.timeout:
            raise ValidationError(_('Connection timeout: Hub server did not respond'))
        except ssl.SSLError as e:
            raise ValidationError(_('SSL Error: %s') % str(e))
        except ConnectionError as e:
            raise ValidationError(_('Connection Error: %s') % str(e))
        except Exception as e:
            raise ValidationError(_('Unexpected error: %s') % str(e))
    
    def _connect_with_retry(self) -> Tuple[int, Any]:
        """
        Connect to hub with retry mechanism.
        
        Implements exponential backoff:
        - Retry 1: 5 seconds delay
        - Retry 2: 10 seconds delay
        - Retry 3: 20 seconds delay
        
        Returns:
            Tuple of (uid, models)
            
        Raises:
            ValidationError: If all retry attempts fail
        """
        self.ensure_one()
        
        max_retries = 3
        delays = [5, 10, 20]
        
        for attempt in range(max_retries):
            try:
                return self._connect_to_hub()
            except (ConnectionError, socket.timeout, ssl.SSLError) as e:
                _logger.warning(f"[RETRY] Connection attempt {attempt + 1}/{max_retries} failed: {str(e)}")
                
                if attempt < max_retries - 1:
                    delay = delays[attempt]
                    _logger.info(f"[RETRY] Waiting {delay} seconds before retry...")
                    time.sleep(delay)
                else:
                    error_msg = f"Failed to connect after {max_retries} attempts: {str(e)}"
                    _logger.error(f"[RETRY] {error_msg}")
                    self.write({
                        'status': 'error',
                        'last_error_message': error_msg,
                        'last_error_date': fields.Datetime.now(),
                    })
                    raise ValidationError(_(error_msg))
    
    # ========== Synchronization Methods ==========
    
    def action_sync_now(self):
        """
        Manually trigger synchronization.
        
        This method:
        1. Checks for concurrent synchronization
        2. Executes synchronization
        3. Displays summary notification
        """
        self.ensure_one()
        
        # Check for concurrent sync
        if self.env.context.get('sync_in_progress'):
            raise UserError(_('Synchronization is already in progress'))
        
        try:
            # Execute sync
            result = self.with_context(sync_in_progress=True)._execute_sync()
            
            # Display summary
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': _('Synchronization Complete'),
                    'message': _('Created: %d, Updated: %d, Errors: %d') % (
                        result['created'],
                        result['updated'],
                        result['errors']
                    ),
                    'type': 'success' if result['errors'] == 0 else 'warning',
                    'sticky': False,
                }
            }
            
        except Exception as e:
            _logger.error(f"[SYNC NOW] Failed: {str(e)}")
            raise UserError(_('Synchronization failed: %s') % str(e))
    
    def _execute_sync(self) -> Dict[str, int]:
        """
        Execute complete synchronization process.
        
        This is the main synchronization method that:
        1. Connects to hub server
        2. Fetches approved partners (paginated)
        3. Matches or creates local partners
        4. Updates sync status and timestamp
        
        Returns:
            Dictionary with counts: {'created': int, 'updated': int, 'errors': int}
        """
        self.ensure_one()
        
        _logger.info(f"[SYNC START] Config: {self.name}, Last sync: {self.last_sync_date}")
        
        start_time = time.time()
        total_created = 0
        total_updated = 0
        total_errors = 0
        
        try:
            # 1. Connect to hub
            uid, models = self._connect_with_retry()
            
            # 2. Build query domain
            # Base domain: only sync confirmed customers
            domain = [
                ('state', '=', 'confirmed'),  # Must be confirmed/validated
                ('customer_rank', '>', 0),     # Must be a customer
            ]
            
            # Apply custom sync filter (Phase 2)
            try:
                custom_filter = self._parse_sync_filter()
                if custom_filter:
                    # Merge custom filter with base domain using AND logic
                    domain = ['&'] * len(custom_filter) + domain + custom_filter
                    _logger.info(f"[SYNC] Applied custom filter: {self.sync_filter_display}")
            except Exception as e:
                _logger.warning(f"[SYNC] Failed to parse sync filter, using base domain only: {str(e)}")
            
            # Add incremental sync filter (unless force_full_sync is enabled)
            if self.last_sync_date and not self.force_full_sync:
                domain.append(('write_date', '>', self.last_sync_date.strftime('%Y-%m-%d %H:%M:%S')))
                _logger.info(f"[SYNC] Incremental sync from: {self.last_sync_date}")
            elif self.force_full_sync:
                _logger.info("[SYNC] Force full sync enabled - syncing all matching records")
            else:
                _logger.info("[SYNC] First sync - syncing all matching records")
            
            _logger.info(f"[SYNC] Query domain: {domain}")
            
            # Get fields to sync
            sync_fields = self._get_sync_fields()
            _logger.info(f"[SYNC] Syncing fields: {sync_fields}")
            
            # Phase 3: Two-stage sync - parents first, then children
            parent_mapping = {}  # Maps hub_id to spoke partner record
            
            # ========== STAGE 1: Sync Parent Partners ==========
            _logger.info("[SYNC STAGE 1] Syncing parent partners (companies)")
            
            # Add parent_id filter to get only parent partners
            parent_domain = domain + [('parent_id', '=', False)]
            
            # 3. Fetch parent partners with pagination
            offset = 0
            limit = 100
            
            while True:
                try:
                    partners = models.execute_kw(
                        self.db_name, uid, self.api_key,
                        'res.partner', 'search_read',
                        [parent_domain],
                        {
                            'fields': sync_fields,
                            'offset': offset,
                            'limit': limit,
                            'order': 'write_date asc'
                        }
                    )
                except xmlrpc.client.Fault as e:
                    # Handle permission errors - try to identify restricted fields
                    if 'access' in str(e).lower() or 'permission' in str(e).lower():
                        _logger.warning(f"[SYNC] Permission error, some fields may be restricted: {str(e)}")
                        # Try again with minimal fields
                        minimal_fields = ['id', 'name', 'write_date']
                        _logger.info(f"[SYNC] Retrying with minimal fields: {minimal_fields}")
                        partners = models.execute_kw(
                            self.db_name, uid, self.api_key,
                            'res.partner', 'search_read',
                            [parent_domain],
                            {
                                'fields': minimal_fields,
                                'offset': offset,
                                'limit': limit,
                                'order': 'write_date asc'
                            }
                        )
                    else:
                        raise
                except socket.timeout:
                    _logger.error(f"[SYNC] Query timeout after 60 seconds (offset={offset})")
                    raise ValidationError(_('Query execution timeout'))
                
                if not partners:
                    break
                
                _logger.info(f"[SYNC] Processing parent batch: offset={offset}, count={len(partners)}")
                
                # 4. Process each parent partner
                for partner_data in partners:
                    try:
                        hub_id = partner_data.get('id')
                        result, spoke_partner = self._match_or_create_partner(partner_data, return_partner=True)
                        
                        # Build parent mapping for child sync
                        if spoke_partner and hub_id:
                            parent_mapping[hub_id] = spoke_partner
                        
                        if result == 'created':
                            total_created += 1
                        elif result == 'updated':
                            total_updated += 1
                    except Exception as e:
                        error_detail = f"Partner: {partner_data.get('name')} (ID: {partner_data.get('id')}), Error: {str(e)}"
                        _logger.error(f"[SYNC ERROR] {error_detail}", exc_info=True)
                        total_errors += 1
                
                # 5. Check error rate
                total_processed = total_created + total_updated + total_errors
                if total_errors > total_processed * 0.5:
                    error_msg = f"More than 50% of records failed ({total_errors}/{total_processed})"
                    _logger.error(f"[SYNC] {error_msg}")
                    self.write({
                        'status': 'error',
                        'last_error_message': error_msg,
                        'last_error_date': fields.Datetime.now(),
                    })
                    raise ValidationError(_(error_msg))
                
                offset += limit
            
            _logger.info(f"[SYNC STAGE 1 COMPLETE] Parents synced: {len(parent_mapping)}")
            
            # ========== STAGE 2: Sync Child Contacts ==========
            if parent_mapping:
                _logger.info("[SYNC STAGE 2] Syncing child contacts")
                child_created, child_updated, child_errors = self._sync_child_contacts(
                    uid, models, parent_mapping, sync_fields
                )
                total_created += child_created
                total_updated += child_updated
                total_errors += child_errors
                _logger.info(
                    f"[SYNC STAGE 2 COMPLETE] Children synced - "
                    f"Created: {child_created}, Updated: {child_updated}, Errors: {child_errors}"
                )
            else:
                _logger.info("[SYNC STAGE 2] Skipped - no parent partners to sync children for")
            
            # 6. Update sync status
            duration = time.time() - start_time
            self.write({
                'last_sync_date': fields.Datetime.now(),
                'status': 'connected',
                'last_error_message': False,
                'last_error_date': False,
                'force_full_sync': False,  # Reset force_full_sync after successful sync
            })
            
            _logger.info(
                f"[SYNC COMPLETE] Config: {self.name}, "
                f"Created: {total_created}, Updated: {total_updated}, "
                f"Errors: {total_errors}, Duration: {duration:.2f}s"
            )
            
            return {
                'created': total_created,
                'updated': total_updated,
                'errors': total_errors,
            }
            
        except Exception as e:
            error_msg = str(e)
            _logger.error(f"[SYNC FAILED] Config: {self.name}, Error: {error_msg}")
            self.write({
                'status': 'error',
                'last_error_message': error_msg,
                'last_error_date': fields.Datetime.now(),
            })
            raise
    
    def _sync_child_contacts(
        self, 
        uid: int, 
        models: Any, 
        parent_mapping: Dict[int, Any],
        sync_fields: List[str]
    ) -> Tuple[int, int, int]:
        """
        Sync child contacts for parent partners (Phase 3).
        
        Args:
            uid: Authenticated user ID
            models: XML-RPC models proxy
            parent_mapping: Dictionary mapping hub parent_id to spoke partner record
            sync_fields: List of fields to sync
            
        Returns:
            Tuple of (created_count, updated_count, error_count)
        """
        created = 0
        updated = 0
        errors = 0
        
        if not parent_mapping:
            return created, updated, errors
        
        # Get hub IDs of parents
        parent_hub_ids = list(parent_mapping.keys())
        
        # Build domain for child contacts
        child_domain = [
            ('parent_id', 'in', parent_hub_ids),
            ('is_company', '=', False),  # Only contacts, not companies
        ]
        
        _logger.info(f"[SYNC CHILDREN] Fetching children for {len(parent_hub_ids)} parents")
        
        # Fetch children with pagination
        offset = 0
        limit = 100
        
        while True:
            try:
                children = models.execute_kw(
                    self.db_name, uid, self.api_key,
                    'res.partner', 'search_read',
                    [child_domain],
                    {
                        'fields': sync_fields + ['parent_id'],  # Ensure parent_id is included
                        'offset': offset,
                        'limit': limit,
                        'order': 'id asc'
                    }
                )
            except Exception as e:
                _logger.error(f"[SYNC CHILDREN] Failed to fetch children: {str(e)}")
                errors += 1
                break
            
            if not children:
                break
            
            _logger.info(f"[SYNC CHILDREN] Processing batch: offset={offset}, count={len(children)}")
            
            # Process each child
            for child_data in children:
                try:
                    # Get parent_id from hub data
                    parent_id_data = child_data.get('parent_id')
                    if not parent_id_data:
                        _logger.warning(f"[SYNC CHILDREN] Child {child_data.get('name')} has no parent_id, skipping")
                        errors += 1
                        continue
                    
                    # Extract hub parent ID (parent_id is [id, name] format)
                    hub_parent_id = parent_id_data[0] if isinstance(parent_id_data, (list, tuple)) else parent_id_data
                    
                    # Check if parent exists in mapping
                    if hub_parent_id not in parent_mapping:
                        _logger.warning(
                            f"[SYNC CHILDREN] Parent {hub_parent_id} not found in mapping for child "
                            f"{child_data.get('name')}, skipping"
                        )
                        errors += 1
                        continue
                    
                    # Get spoke parent record
                    spoke_parent = parent_mapping[hub_parent_id]
                    
                    # Replace parent_id with spoke ID
                    child_data['parent_id'] = spoke_parent.id
                    
                    # Match or create child
                    result = self._match_or_create_partner(child_data, is_child=True)
                    
                    if result == 'created':
                        created += 1
                        _logger.info(
                            f"[SYNC CHILDREN] Created child '{child_data.get('name')}' "
                            f"for parent '{spoke_parent.name}'"
                        )
                    elif result == 'updated':
                        updated += 1
                        _logger.info(
                            f"[SYNC CHILDREN] Updated child '{child_data.get('name')}' "
                            f"for parent '{spoke_parent.name}'"
                        )
                        
                except Exception as e:
                    error_detail = f"Child: {child_data.get('name')} (ID: {child_data.get('id')}), Error: {str(e)}"
                    _logger.error(f"[SYNC CHILDREN ERROR] {error_detail}", exc_info=True)
                    errors += 1
            
            offset += limit
        
        return created, updated, errors
    
    # ========== Partner Matching Methods ==========
    
    def _update_partner(
        self, 
        partner, 
        partner_data: Dict[str, Any], 
        match_strategy: str,
        is_child: bool = False
    ) -> str:
        """
        Helper method to update partner and log the operation.
        
        Args:
            partner: Existing partner record to update
            partner_data: Partner data from hub server
            match_strategy: Strategy used to match (e.g., 'x_hub_id', 'VAT', 'email')
            is_child: If True, this is a child contact (affects logging)
            
        Returns:
            'updated'
        """
        self.ensure_one()
        hub_id = partner_data.get('id')
        partner_name = partner_data.get('name', 'Unknown')
        old_sync_date = partner.x_last_sync_date
        log_prefix = "[SYNC CHILDREN]" if is_child else "[SYNC]"
        
        vals = self._prepare_partner_vals(partner_data)
        if vals:
            partner.write(vals)
            new_sync_date = partner.x_last_sync_date
            
            _logger.info(
                f"{log_prefix} Partner '{partner_name}' (Hub ID: {hub_id}) "
                f"- updated (matched by {match_strategy}), "
                f"previous sync: {old_sync_date}, new sync: {new_sync_date}"
            )
        else:
            _logger.warning(f"{log_prefix} No values to update for partner '{partner_name}' (Hub ID: {hub_id})")
        
        return 'updated'
    
    def _match_or_create_partner(
        self, 
        partner_data: Dict[str, Any], 
        return_partner: bool = False,
        is_child: bool = False
    ):
        """
        Match or create partner record using enhanced 5-level waterfall strategy.
        
        Matching strategy priority:
        1. x_hub_id (most reliable)
        2. VAT
        3. email
        4. ref
        5. name + phone
        
        Args:
            partner_data: Partner data from hub server
            return_partner: If True, return tuple (result, partner_record)
            is_child: If True, this is a child contact (affects logging)
            
        Returns:
            If return_partner=False: 'created' or 'updated'
            If return_partner=True: tuple ('created'|'updated', partner_record)
        """
        self.ensure_one()
        Partner = self.env['res.partner']
        
        # Use context to skip stage validation during sync
        Partner = Partner.with_context(skip_required_field_check=True)
        
        hub_id = partner_data.get('id')
        partner_name = partner_data.get('name', 'Unknown')
        log_prefix = "[SYNC CHILDREN]" if is_child else "[SYNC]"
        
        # Level 1: x_hub_id match (highest priority - most reliable)
        if hub_id:
            existing = Partner.search([
                ('x_hub_id', '=', hub_id),
                ('x_hub_id', '!=', False)
            ], limit=1)
            
            if existing:
                result = self._update_partner(existing, partner_data, 'x_hub_id', is_child=is_child)
                return (result, existing) if return_partner else result
        
        # Level 2: VAT match
        if partner_data.get('vat'):
            existing = Partner.search([
                ('vat', '=', partner_data['vat']),
                ('vat', '!=', False)
            ])
            
            if existing:
                if len(existing) > 1:
                    _logger.warning(
                        f"{log_prefix} Multiple partners match VAT '{partner_data['vat']}': "
                        f"IDs {existing.ids}. Using most recent (ID: {existing[0].id})"
                    )
                    existing = existing[0]
                
                # Backfill x_hub_id if missing
                if not existing.x_hub_id and hub_id:
                    existing.x_hub_id = hub_id
                    _logger.info(f"{log_prefix} Backfilled x_hub_id={hub_id} for partner '{existing.name}'")
                result = self._update_partner(existing, partner_data, 'VAT', is_child=is_child)
                return (result, existing) if return_partner else result
        
        # Level 3: Email match
        if partner_data.get('email'):
            existing = Partner.search([
                ('email', '=', partner_data['email']),
                ('email', '!=', False)
            ])
            
            if existing:
                if len(existing) > 1:
                    _logger.warning(
                        f"{log_prefix} Multiple partners match email '{partner_data['email']}': "
                        f"IDs {existing.ids}. Using most recent (ID: {existing[0].id})"
                    )
                    existing = existing[0]
                
                # Backfill x_hub_id if missing
                if not existing.x_hub_id and hub_id:
                    existing.x_hub_id = hub_id
                    _logger.info(f"{log_prefix} Backfilled x_hub_id={hub_id} for partner '{existing.name}'")
                result = self._update_partner(existing, partner_data, 'email', is_child=is_child)
                return (result, existing) if return_partner else result
        
        # Level 4: Ref match
        if partner_data.get('ref'):
            existing = Partner.search([
                ('ref', '=', partner_data['ref']),
                ('ref', '!=', False)
            ])
            
            if existing:
                if len(existing) > 1:
                    _logger.warning(
                        f"{log_prefix} Multiple partners match ref '{partner_data['ref']}': "
                        f"IDs {existing.ids}. Using most recent (ID: {existing[0].id})"
                    )
                    existing = existing[0]
                
                # Backfill x_hub_id if missing
                if not existing.x_hub_id and hub_id:
                    existing.x_hub_id = hub_id
                    _logger.info(f"{log_prefix} Backfilled x_hub_id={hub_id} for partner '{existing.name}'")
                result = self._update_partner(existing, partner_data, 'ref', is_child=is_child)
                return (result, existing) if return_partner else result
        
        # Level 5: Name + Phone match
        if partner_data.get('name') and partner_data.get('phone'):
            existing = Partner.search([
                ('name', '=', partner_data['name']),
                ('phone', '=', partner_data['phone'])
            ])
            
            if existing:
                if len(existing) > 1:
                    _logger.warning(
                        f"{log_prefix} Multiple partners match name+phone '{partner_data['name']}'/'{partner_data['phone']}': "
                        f"IDs {existing.ids}. Using most recent (ID: {existing[0].id})"
                    )
                    existing = existing[0]
                
                # Backfill x_hub_id if missing
                if not existing.x_hub_id and hub_id:
                    existing.x_hub_id = hub_id
                    _logger.info(f"{log_prefix} Backfilled x_hub_id={hub_id} for partner '{existing.name}'")
                result = self._update_partner(existing, partner_data, 'name+phone', is_child=is_child)
                return (result, existing) if return_partner else result
        
        # No match found - create new partner
        vals = self._prepare_partner_vals(partner_data)
        new_partner = Partner.create(vals)
        _logger.info(f"{log_prefix} Partner '{partner_name}' (Hub ID: {hub_id}) - created")
        return ('created', new_partner) if return_partner else 'created'
    
    def _prepare_partner_vals(self, partner_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Prepare partner values for create/write.
        
        This method:
        1. Validates required fields
        2. Maps hub fields to local fields
        3. Handles many2one relationships
        4. Sets sync metadata (x_source, x_hub_id)
        
        Args:
            partner_data: Partner data from hub server
            
        Returns:
            Dictionary of values for create/write
            
        Raises:
            ValidationError: If required fields are missing
        """
        self.ensure_one()
        
        # Validate required fields
        if not partner_data.get('name'):
            raise ValidationError(_('Missing required field: name'))
        
        # Start with basic required fields
        vals = {
            'name': partner_data['name'],
            'x_source': 'central_hub',
            'x_hub_id': partner_data['id'],
            'x_last_sync_date': fields.Datetime.now(),
        }
        
        # Get list of fields that should be synced
        sync_fields = self._get_sync_fields()
        
        # Track processed and skipped fields for debugging
        fields_processed = []
        fields_skipped = []
        
        # Simple fields (Char, Text, Integer, Float, Boolean, Date, Datetime)
        simple_fields = [
            'vat', 'phone', 'email', 'mobile', 'website',
            'street', 'street2', 'city', 'zip',
            'comment', 'ref', 'function', 'title',
            'customer_rank', 'supplier_rank',
            'is_company', 'company_type',
            # Custom fields
            'x_registration_address', 'is_restricted',
            'validated', 'can_review', 'has_comment', 
            'need_validation', 'rejected', 'validated_date',
        ]
        
        for field_name in simple_fields:
            if field_name in sync_fields:
                if field_name in partner_data:
                    vals[field_name] = partner_data.get(field_name)
                    fields_processed.append(field_name)
                else:
                    fields_skipped.append(field_name)
        
        # Many2one fields - need special handling
        many2one_fields = {
            'country_id': 'res.country',
            'state_id': 'res.country.state',
            'user_id': 'res.users',
            'stage_id': 'res.partner.stage',
            # Note: x_brand_id and x_series_id removed as they don't exist
            # The actual brand field (existingbrand_ids) is Many2many and not supported
        }
        
        for field_name, model_name in many2one_fields.items():
            if field_name in sync_fields and partner_data.get(field_name):
                # Extract ID from [id, name] format
                field_value = partner_data[field_name]
                if isinstance(field_value, list) and len(field_value) > 0:
                    record_id = field_value[0]
                else:
                    record_id = field_value
                
                # Check if model exists locally
                if model_name not in self.env:
                    _logger.warning(f"[SYNC] Model {model_name} not found locally, skipping {field_name}")
                    continue
                
                # Verify record exists locally
                if record_id and self.env[model_name].browse(record_id).exists():
                    vals[field_name] = record_id
                else:
                    _logger.warning(f"[SYNC] {field_name} ID {record_id} not found locally for {model_name}")
                    vals[field_name] = False
        
        # Special handling for parent_id (Phase 3)
        if 'parent_id' in sync_fields and partner_data.get('parent_id'):
            parent_value = partner_data['parent_id']
            
            # Check if parent_id is already a spoke ID (from _sync_child_contacts)
            if isinstance(parent_value, int):
                # Already converted to spoke ID
                if self.env['res.partner'].browse(parent_value).exists():
                    vals['parent_id'] = parent_value
                    fields_processed.append('parent_id')
                else:
                    _logger.warning(f"[SYNC] parent_id {parent_value} not found locally")
                    vals['parent_id'] = False
            else:
                # Hub format [id, name] - need to find spoke partner by x_hub_id
                hub_parent_id = parent_value[0] if isinstance(parent_value, (list, tuple)) else parent_value
                spoke_parent = self.env['res.partner'].search([
                    ('x_hub_id', '=', hub_parent_id),
                    ('x_source', '=', 'central_hub')
                ], limit=1)
                
                if spoke_parent:
                    vals['parent_id'] = spoke_parent.id
                    fields_processed.append('parent_id')
                else:
                    _logger.warning(
                        f"[SYNC] Parent with hub_id {hub_parent_id} not found locally, "
                        f"child '{partner_data.get('name')}' will have no parent"
                    )
                    vals['parent_id'] = False
        
        # Many2many fields - need special handling
        many2many_fields = {
            'team_ids': 'crm.team',
            'reviewer_ids': 'res.users',
        }
        
        for field_name, model_name in many2many_fields.items():
            if field_name in sync_fields and partner_data.get(field_name):
                # Extract IDs from list
                field_value = partner_data[field_name]
                if isinstance(field_value, list):
                    # Filter out non-existent records
                    if model_name in self.env:
                        existing_ids = [
                            rec_id for rec_id in field_value 
                            if self.env[model_name].browse(rec_id).exists()
                        ]
                        if existing_ids:
                            vals[field_name] = [(6, 0, existing_ids)]
                        else:
                            _logger.warning(f"[SYNC] No valid IDs found for {field_name}")
                    else:
                        _logger.warning(f"[SYNC] Model {model_name} not found locally, skipping {field_name}")
        
        # Handle state field if it exists
        if 'state' in sync_fields and partner_data.get('state'):
            # Check if state field exists in local res.partner model
            if 'state' in self.env['res.partner']._fields:
                vals['state'] = partner_data['state']
                fields_processed.append('state')
            else:
                _logger.debug(f"[SYNC] State field not found in local res.partner model, skipping")
                fields_skipped.append('state')
        
        # Log skipped fields for debugging
        if fields_skipped:
            _logger.debug(
                f"[SYNC] Fields in sync_fields but not in hub data for partner "
                f"'{partner_data.get('name')}': {fields_skipped}"
            )
        
        return vals


    @api.model
    def _setup_cron_job(self):
        """
        Create or update the scheduled action for automatic synchronization.
        This method is called during module installation/upgrade.
        """
        cron_vals = {
            'name': 'Sync Central CRM Data',
            'model_id': self.env['ir.model']._get('sync.central.config').id,
            'state': 'code',
            'code': "model.search([('active', '=', True)])._execute_sync()",
            'interval_number': 1,
            'interval_type': 'hours',
            'active': True,
        }

        # Check if cron already exists
        cron = self.env.ref('global_crm_spoke.ir_cron_sync_central_crm', raise_if_not_found=False)

        if cron:
            cron.write(cron_vals)
            _logger.info("[CRON SETUP] Updated existing cron job")
        else:
            cron = self.env['ir.cron'].create(cron_vals)
            # Create external ID for the cron
            self.env['ir.model.data'].create({
                'name': 'ir_cron_sync_central_crm',
                'module': 'global_crm_spoke',
                'model': 'ir.cron',
                'res_id': cron.id,
            })
            _logger.info("[CRON SETUP] Created new cron job")

