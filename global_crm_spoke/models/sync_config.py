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
    
    hub_company_id = fields.Integer(
        string='Hub Company ID',
        default=0,
        help=(
            'The company ID on the Hub server to sync from. '
            'Leave 0 to sync all companies accessible to the bot user. '
            'Set to a specific company ID to sync only that company\'s customers. '
            'Find the ID in Hub > Settings > Companies > open the company, check the URL.'
        )
    )

    mapping_ids = fields.One2many(
        'sync.field.mapping',
        'config_id',
        string='Field Name Mappings',
        help='Configure name mappings for relational fields where Hub and Spoke use different names.'
    )

    def action_auto_generate_mappings(self):
        """
        Connect to Hub, fetch all records for each supported model,
        and create mapping entries with hub_name = spoke_name (if not already existing).
        This gives a complete list that users can then edit for name differences.
        """
        self.ensure_one()
        uid, hub_models = self._connect_to_hub()

        SUPPORTED_MODELS = [
            'crm.team',
            'vertical.option',
            'product.brand',
            'partner.department',
        ]

        created_count = 0
        skipped_count = 0

        for model_name in SUPPORTED_MODELS:
            # Check if model exists on Hub
            try:
                hub_records = hub_models.execute_kw(
                    self.db_name, uid, self.api_key,
                    model_name, 'search_read',
                    [[]],
                    {'fields': ['id', 'name']}
                )
            except Exception as e:
                _logger.warning(f"[AUTO MAP] Model '{model_name}' not found on Hub: {e}")
                continue

            for hr in hub_records:
                hub_name = hr['name']
                if isinstance(hub_name, dict):
                    hub_name = hub_name.get('en_US') or next(iter(hub_name.values()), '')
                if not hub_name:
                    continue

                # Skip if already exists
                existing = self.env['sync.field.mapping'].search([
                    ('config_id', '=', self.id),
                    ('model_name', '=', model_name),
                    ('hub_name', '=', hub_name),
                ], limit=1)

                if existing:
                    skipped_count += 1
                    continue

                self.env['sync.field.mapping'].create({
                    'config_id': self.id,
                    'model_name': model_name,
                    'hub_name': hub_name,
                    'spoke_name': hub_name,  # default: same name
                })
                created_count += 1

        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': _('Auto-Generate Complete'),
                'message': _('Created: %d new mappings, Skipped: %d existing.') % (created_count, skipped_count),
                'type': 'success',
                'sticky': False,
            }
        }
    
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
    
    # ========== Connection Methods ==========
    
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
            
            # Test a simple query - count official cooperation partners
            partner_count = models.execute_kw(
                self.db_name, uid, self.api_key,
                'res.partner', 'search_count',
                [[('is_official_cooperation', '=', True)]]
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
                    'message': _('Successfully connected to hub server. Found %d official cooperation partners.') % partner_count,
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
            
            # 2. Pre-build name mapping for all relational fields
            # Maps: {model_name: {hub_record_id: local_record_id}}
            field_id_maps = {}

            # Helper: build map for one model using SyncFieldMapping table
            def _build_map(hub_model, local_model, hub_uid, hub_models_proxy):
                """
                Fetch all records of hub_model from hub, then resolve local IDs
                using SyncFieldMapping entries (name override) or direct name match.
                """
                id_map = {}
                try:
                    hub_records = hub_models_proxy.execute_kw(
                        self.db_name, hub_uid, self.api_key,
                        hub_model, 'search_read',
                        [[]],
                        {'fields': ['id', 'name']}
                    )
                    # Load name overrides from mapping table for this model (active only)
                    overrides = {
                        m.hub_name: m.spoke_name
                        for m in self.env['sync.field.mapping'].search([
                            ('config_id', '=', self.id),
                            ('model_name', '=', hub_model),
                            ('active', '=', True),
                        ])
                    }
                    for hr in hub_records:
                        hub_name = hr['name']
                        if isinstance(hub_name, dict):
                            hub_name = hub_name.get('en_US') or next(iter(hub_name.values()), '')
                        spoke_name = overrides.get(hub_name, hub_name)
                        local = self.env[local_model].search([('name', '=', spoke_name)], limit=1)
                        if local:
                            id_map[hr['id']] = local.id
                        else:
                            _logger.debug(f"[SYNC MAP] {hub_model} '{hub_name}' → '{spoke_name}' not found locally")
                except Exception as e:
                    _logger.warning(f"[SYNC MAP] Could not build map for {hub_model}: {e}")
                return id_map

            # Build maps for all supported relational fields (only if field exists locally)
            partner_fields = self.env['res.partner']._fields

            if 'team_ids' in partner_fields:
                field_id_maps['crm.team'] = _build_map('crm.team', 'crm.team', uid, models)
                _logger.info(f"[SYNC] team map: {len(field_id_maps['crm.team'])} entries")

            if 'vertical_ids' in partner_fields:
                field_id_maps['vertical.option'] = _build_map('vertical.option', 'vertical.option', uid, models)
                _logger.info(f"[SYNC] vertical map: {len(field_id_maps['vertical.option'])} entries")

            if 'existingbrand_ids' in partner_fields:
                field_id_maps['product.brand'] = _build_map('product.brand', 'product.brand', uid, models)
                _logger.info(f"[SYNC] brand map: {len(field_id_maps['product.brand'])} entries")

            if 'department_id' in partner_fields:
                field_id_maps['partner.department'] = _build_map('partner.department', 'partner.department', uid, models)
                _logger.info(f"[SYNC] department map: {len(field_id_maps['partner.department'])} entries")

            # 3. Build query domain - only official cooperation partners
            domain = [('is_official_cooperation', '=', True)]
            if self.hub_company_id:
                domain.append(('company_id', '=', self.hub_company_id))
            if self.last_sync_date:
                domain.append(('write_date', '>', self.last_sync_date.strftime('%Y-%m-%d %H:%M:%S')))
            
            _logger.info(f"[SYNC] Query domain: {domain}")
            
            # 4. Fetch partners with pagination
            # Build fetch fields list dynamically - only request fields that exist on Hub
            # Core fields always fetched
            fetch_fields = [
                'id', 'name', 'is_company', 'company_type',
                'vat',
                'phone', 'email', 'mobile',
                'street', 'street2', 'city', 'zip', 'country_id', 'state_id',
                'website', 'industry_id',
                'is_official_cooperation',
                'company_id',
                'write_date',
            ]
            # Optional fields - check existence on Hub first
            # is_customer is optional because it's defined in partner_stage module (may not exist on Hub)
            optional_hub_fields = [
                'email2', 'registered_address', 'business_registration_no',
                'port_of_discharge', 'open_for_business',
                'is_customer', 'is_restricted', 'team_ids',
                'vertical_ids', 'existingbrand_ids',
            ]
            try:
                hub_partner_fields_info = models.execute_kw(
                    self.db_name, uid, self.api_key,
                    'res.partner', 'fields_get',
                    [], {'attributes': ['string']}
                )
                for f in optional_hub_fields:
                    if f in hub_partner_fields_info:
                        fetch_fields.append(f)
                    else:
                        _logger.debug(f"[SYNC] Hub does not have field '{f}', skipping")
            except Exception as e:
                _logger.warning(f"[SYNC] Could not check hub fields, using core fields only: {e}")

            _logger.info(f"[SYNC] Fetching fields: {fetch_fields}")

            offset = 0
            limit = 100
            
            while True:
                try:
                    partners = models.execute_kw(
                        self.db_name, uid, self.api_key,
                        'res.partner', 'search_read',
                        [domain],
                        {
                            'fields': fetch_fields,
                            'offset': offset,
                            'limit': limit,
                            'order': 'write_date asc'
                        }
                    )
                except socket.timeout:
                    _logger.error(f"[SYNC] Query timeout after 60 seconds (offset={offset})")
                    raise ValidationError(_('Query execution timeout'))
                
                if not partners:
                    break
                
                _logger.info(f"[SYNC] Processing batch: offset={offset}, count={len(partners)}")
                
                # 5. Process each partner (company-level only, children handled separately)
                sync_date_now = fields.Datetime.now()
                for partner_data in partners:
                    try:
                        result, local_partner = self._match_or_create_partner(partner_data, field_id_maps)
                        if result == 'created':
                            total_created += 1
                        elif result == 'updated':
                            total_updated += 1

                        # Write sync log
                        self.env['sync.log'].create({
                            'config_id': self.id,
                            'sync_date': sync_date_now,
                            'partner_id': local_partner.id if local_partner else False,
                            'partner_name': partner_data.get('name', ''),
                            'hub_partner_id': partner_data.get('id', 0),
                            'operation': result,
                            'is_company': partner_data.get('is_company', False),
                            'company_id': local_partner.company_id.id if local_partner and local_partner.company_id else False,
                        })

                        # 4b. Sync child contacts if this is a company
                        if partner_data.get('is_company') and partner_data.get('id'):
                            child_results = self._sync_child_contacts(uid, models, partner_data, field_id_maps)
                            total_created += child_results.get('created', 0)
                            total_updated += child_results.get('updated', 0)
                            total_errors += child_results.get('errors', 0)

                    except Exception as e:
                        error_detail = f"Partner: {partner_data.get('name')} (ID: {partner_data.get('id')}), Error: {str(e)}"
                        _logger.error(f"[SYNC ERROR] {error_detail}", exc_info=True)
                        total_errors += 1
                        # Log the error
                        self.env['sync.log'].create({
                            'config_id': self.id,
                            'sync_date': sync_date_now,
                            'partner_name': partner_data.get('name', ''),
                            'hub_partner_id': partner_data.get('id', 0),
                            'operation': 'error',
                            'is_company': partner_data.get('is_company', False),
                            'error_message': str(e),
                        })
                
                # 6. Check error rate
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
            
            # 7. Update sync status
            duration = time.time() - start_time
            self.write({
                'last_sync_date': fields.Datetime.now(),
                'status': 'connected',
                'last_error_message': False,
                'last_error_date': False,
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
    
    # ========== Partner Matching Methods ==========
    
    def _match_or_create_partner(self, partner_data: Dict[str, Any], field_id_maps: Dict[str, Dict] = None) -> Tuple[str, Any]:
        """
        Match or create partner record.

        Returns:
            Tuple of ('created'|'updated', partner_record)
        """
        self.ensure_one()
        Partner = self.env['res.partner']

        # Use context to skip stage validation during sync
        Partner = Partner.with_context(
            skip_required_field_check=True,
            skip_child_contact_check=True,
        )

        # Strategy 0: Hub ID matching (most reliable after first sync)
        if partner_data.get('id'):
            existing = Partner.search([('x_hub_id', '=', partner_data['id'])], limit=1)
            if existing:
                vals = self._prepare_partner_vals(partner_data, field_id_maps)
                existing.write(vals)
                _logger.info(f"[SYNC] Partner '{partner_data['name']}' (Hub ID: {partner_data['id']}) - updated (hub_id match)")
                return 'updated', existing

        # Strategy 1: VAT matching (highest priority for new records)
        if partner_data.get('vat'):
            existing = Partner.search([
                ('vat', '=', partner_data['vat']),
                ('vat', '!=', False)
            ], limit=1)

            if existing:
                vals = self._prepare_partner_vals(partner_data, field_id_maps)
                existing.write(vals)
                _logger.info(f"[SYNC] Partner '{partner_data['name']}' (Hub ID: {partner_data['id']}) - updated (VAT match)")
                return 'updated', existing

        # Strategy 2: Name + Phone matching
        if partner_data.get('name') and partner_data.get('phone'):
            existing = Partner.search([
                ('name', '=', partner_data['name']),
                ('phone', '=', partner_data['phone'])
            ], limit=1)

            if existing:
                vals = self._prepare_partner_vals(partner_data, field_id_maps)
                existing.write(vals)
                _logger.info(f"[SYNC] Partner '{partner_data['name']}' (Hub ID: {partner_data['id']}) - updated (name+phone match)")
                return 'updated', existing

        # Strategy 3: Create new partner
        vals = self._prepare_partner_vals(partner_data, field_id_maps)
        new_partner = Partner.create(vals)
        _logger.info(f"[SYNC] Partner '{partner_data['name']}' (Hub ID: {partner_data['id']}) - created")
        return 'created', new_partner
    
    def _find_local_partner(self, partner_data: Dict[str, Any]):
        """Find the local partner record corresponding to hub partner_data. Returns record or False."""
        Partner = self.env['res.partner'].with_context(
            skip_required_field_check=True,
            skip_child_contact_check=True,
        )
        if partner_data.get('id'):
            existing = Partner.search([('x_hub_id', '=', partner_data['id'])], limit=1)
            if existing:
                return existing
        if partner_data.get('vat'):
            existing = Partner.search([('vat', '=', partner_data['vat']), ('vat', '!=', False)], limit=1)
            if existing:
                return existing
        if partner_data.get('name') and partner_data.get('phone'):
            existing = Partner.search([
                ('name', '=', partner_data['name']),
                ('phone', '=', partner_data['phone']),
            ], limit=1)
            if existing:
                return existing
        return False
    
    def _sync_child_contacts(self, uid: int, models: Any, company_data: Dict[str, Any], field_id_maps: Dict[str, Dict] = None) -> Dict[str, int]:
        """
        Fetch and sync child contacts (联系人) of a company partner from hub.
        
        Synced fields (per 创建联系人 form):
        - name (联系人姓名) *required
        - title (称谓)
        - function (工作职位)
        - department (部门)
        - website (Social Media Link)
        - email (邮箱) - mandatory for approval stage
        - phone (电话) - mandatory for approval stage
        - mobile (手机)
        - comment (备用邮箱/备注)
        """
        hub_company_id = company_data['id']
        created = updated = errors = 0
        
        try:
            # Build child fetch fields dynamically
            child_fetch_fields = ['id', 'name', 'title', 'function', 'email', 'phone', 'mobile', 'website', 'comment']
            child_optional = ['social_media_link', 'department_id']
            try:
                hub_fields_info = models.execute_kw(
                    self.db_name, uid, self.api_key,
                    'res.partner', 'fields_get', [], {'attributes': ['string']}
                )
                for f in child_optional:
                    if f in hub_fields_info:
                        child_fetch_fields.append(f)
            except Exception:
                pass

            children = models.execute_kw(
                self.db_name, uid, self.api_key,
                'res.partner', 'search_read',
                [[('parent_id', '=', hub_company_id), ('type', '=', 'contact')]],
                {'fields': child_fetch_fields}
            )
        except Exception as e:
            _logger.error(f"[SYNC CHILD] Failed to fetch children for hub company {hub_company_id}: {e}")
            return {'created': 0, 'updated': 0, 'errors': 1}
        
        if not children:
            return {'created': 0, 'updated': 0, 'errors': 0}
        
        local_parent = self._find_local_partner(company_data)
        if not local_parent:
            _logger.warning(
                f"[SYNC CHILD] Local parent not found for hub company {hub_company_id} "
                f"({company_data.get('name')}), skipping {len(children)} children"
            )
            return {'created': 0, 'updated': 0, 'errors': len(children)}
        
        Partner = self.env['res.partner'].with_context(
            skip_required_field_check=True,
            skip_child_contact_check=True,
        )
        
        for child_data in children:
            try:
                vals = self._prepare_child_contact_vals(child_data, local_parent.id, field_id_maps)
                
                # Match by hub_id first, then by name+parent
                existing = Partner.search([('x_hub_id', '=', child_data['id'])], limit=1)
                if not existing:
                    existing = Partner.search([
                        ('name', '=', child_data['name']),
                        ('parent_id', '=', local_parent.id),
                        ('type', '=', 'contact'),
                    ], limit=1)
                
                if existing:
                    existing.write(vals)
                    _logger.debug(f"[SYNC CHILD] Updated '{child_data['name']}' under '{local_parent.name}'")
                    updated += 1
                else:
                    Partner.create(vals)
                    _logger.debug(f"[SYNC CHILD] Created '{child_data['name']}' under '{local_parent.name}'")
                    created += 1
            except Exception as e:
                _logger.error(
                    f"[SYNC CHILD ERROR] '{child_data.get('name')}' (Hub ID: {child_data.get('id')}): {e}",
                    exc_info=True
                )
                errors += 1
        
        _logger.info(
            f"[SYNC CHILD] Company '{company_data.get('name')}': "
            f"created={created}, updated={updated}, errors={errors}"
        )
        return {'created': created, 'updated': updated, 'errors': errors}
    
    def _prepare_child_contact_vals(self, child_data: Dict[str, Any], local_parent_id: int, field_id_maps: Dict[str, Dict] = None) -> Dict[str, Any]:
        """
        Prepare vals for a child contact record.
        Fields per 创建联系人 form screenshot.
        """
        if not child_data.get('name'):
            raise ValidationError(_('Child contact missing required field: name'))
        
        vals = {
            'name': child_data['name'],
            'parent_id': local_parent_id,
            'type': 'contact',
            'email': child_data.get('email') or False,
            'phone': child_data.get('phone') or False,
            'mobile': child_data.get('mobile') or False,
            'function': child_data.get('function') or False,
            'website': child_data.get('website') or False,
            'comment': child_data.get('comment') or False,
            'x_source': 'central_hub',
            'x_hub_id': child_data['id'],
        }
        
        # social_media_link only exists if partner_custom_fields is installed
        if 'social_media_link' in self.env['res.partner']._fields:
            vals['social_media_link'] = child_data.get('social_media_link') or False
        
        # Handle title (many2one: res.partner.title)
        if child_data.get('title'):
            title_id = child_data['title'][0] if isinstance(child_data['title'], list) else child_data['title']
            if self.env['res.partner.title'].browse(title_id).exists():
                vals['title'] = title_id

        # department_id (Many2one: partner.department) - resolve by name via field_id_maps
        if 'department_id' in self.env['res.partner']._fields and child_data.get('department_id'):
            hub_dept = child_data['department_id']
            hub_dept_id = hub_dept[0] if isinstance(hub_dept, list) else hub_dept
            dept_map = (field_id_maps or {}).get('partner.department', {})
            local_dept_id = dept_map.get(hub_dept_id)
            vals['department_id'] = local_dept_id or False

        return vals
    
    def _prepare_partner_vals(self, partner_data: Dict[str, Any], field_id_maps: Dict[str, Dict] = None) -> Dict[str, Any]:
        """
        Prepare partner values for create/write.
        
        Syncs all fields required by partner_official_stage_notify:
        - Basic: name, is_company, vat
        - Contact: phone, email, mobile
        - Address: street, street2, city, zip, country_id, state_id
        - Business: website, industry_id
        - Official cooperation flag: is_official_cooperation
        - Sync metadata: x_source, x_hub_id
        """
        self.ensure_one()
        
        if not partner_data.get('name'):
            raise ValidationError(_('Missing required field: name'))
        
        vals = {
            'name': partner_data['name'],
            'is_company': partner_data.get('is_company', False),
            'vat': partner_data.get('vat') or False,
            'phone': partner_data.get('phone') or False,
            'email': partner_data.get('email') or False,
            'mobile': partner_data.get('mobile') or False,
            'street': partner_data.get('street') or False,
            'street2': partner_data.get('street2') or False,
            'city': partner_data.get('city') or False,
            'zip': partner_data.get('zip') or False,
            'website': partner_data.get('website') or False,
            'x_source': 'central_hub',
            'x_hub_id': partner_data['id'],
        }
        
        # is_official_cooperation only exists if partner_official_stage_notify is installed
        if 'is_official_cooperation' in self.env['res.partner']._fields:
            vals['is_official_cooperation'] = partner_data.get('is_official_cooperation', False)
        
        # Custom fields from partner_custom_fields module (check existence before writing)
        partner_fields = self.env['res.partner']._fields
        custom_field_map = {
            'registered_address': partner_data.get('registered_address') or False,
            'business_registration_no': partner_data.get('business_registration_no') or False,
            'port_of_discharge': partner_data.get('port_of_discharge') or False,
            'open_for_business': partner_data.get('open_for_business') or False,
            'email2': partner_data.get('email2') or False,
        }
        for field_name, value in custom_field_map.items():
            if field_name in partner_fields:
                vals[field_name] = value
        
        # Handle country_id (many2one)
        if partner_data.get('country_id'):
            country_id = partner_data['country_id'][0] if isinstance(partner_data['country_id'], list) else partner_data['country_id']
            if self.env['res.country'].browse(country_id).exists():
                vals['country_id'] = country_id
            else:
                _logger.warning(f"[SYNC] Country ID {country_id} not found locally, skipping")
                vals['country_id'] = False
        
        # Handle state_id / province (many2one: res.country.state)
        if partner_data.get('state_id'):
            state_id = partner_data['state_id'][0] if isinstance(partner_data['state_id'], list) else partner_data['state_id']
            if self.env['res.country.state'].browse(state_id).exists():
                vals['state_id'] = state_id
            else:
                _logger.warning(f"[SYNC] State ID {state_id} not found locally, skipping")
        
        # Handle industry_id (many2one: res.partner.industry)
        if partner_data.get('industry_id'):
            industry_id = partner_data['industry_id'][0] if isinstance(partner_data['industry_id'], list) else partner_data['industry_id']
            if 'res.partner.industry' in self.env and self.env['res.partner.industry'].browse(industry_id).exists():
                vals['industry_id'] = industry_id
            else:
                _logger.debug(f"[SYNC] Industry ID {industry_id} not found locally, skipping")

        # Handle company_id (many2one: res.company) - match by name
        if partner_data.get('company_id'):
            hub_company = partner_data['company_id']
            hub_company_name = hub_company[1] if isinstance(hub_company, list) else False
            if hub_company_name:
                local_company = self.env['res.company'].search([('name', '=', hub_company_name)], limit=1)
                if local_company:
                    vals['company_id'] = local_company.id
                else:
                    _logger.debug(f"[SYNC] Company '{hub_company_name}' not found locally, skipping company_id")

        # is_customer: defined in partner_stage module as a real Boolean field
        if 'is_customer' in self.env['res.partner']._fields and 'is_customer' in partner_data:
            vals['is_customer'] = bool(partner_data.get('is_customer', False))

        # is_restricted (from customer_access_control module)
        if 'is_restricted' in self.env['res.partner']._fields and 'is_restricted' in partner_data:
            vals['is_restricted'] = partner_data.get('is_restricted', False)

        # Helper to resolve Many2many hub IDs → local IDs using field_id_maps
        def _resolve_m2m(hub_field_name, odoo_field_name, map_key):
            if odoo_field_name not in partner_fields:
                return
            id_map = (field_id_maps or {}).get(map_key, {})
            hub_ids = partner_data.get(hub_field_name) or []
            local_ids = [id_map[hid] for hid in hub_ids if hid in id_map]
            vals[odoo_field_name] = [(6, 0, local_ids)]

        _resolve_m2m('team_ids',         'team_ids',         'crm.team')
        _resolve_m2m('vertical_ids',     'vertical_ids',     'vertical.option')
        _resolve_m2m('existingbrand_ids','existingbrand_ids','product.brand')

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



class SyncFieldMapping(models.Model):
    """
    Name-based mapping table for Many2one / Many2many relational fields
    between Hub and Spoke servers.

    Since Hub and Spoke are independent Odoo instances, record IDs differ.
    This table maps Hub record names to Spoke record names for each model,
    allowing the sync engine to resolve the correct local ID.

    Supported models (configured via UI):
    - crm.team          → partner.team_ids       (Authorized Sales Teams)
    - vertical.option   → partner.vertical_ids   (Vertical)
    - product.brand     → partner.existingbrand_ids (Existing Brand Serving)
    - partner.department → partner.department_id  (Department, child contacts)
    """

    _name = 'sync.field.mapping'
    _description = 'Sync Field Name Mapping'
    _order = 'model_name, hub_name'

    config_id = fields.Many2one(
        'sync.central.config',
        string='Sync Config',
        required=True,
        ondelete='cascade',
    )

    model_name = fields.Selection([
        ('crm.team',           'Sales Team (授权销售团队)'),
        ('vertical.option',    'Vertical'),
        ('product.brand',      'Existing Brand Serving (现有品牌服务)'),
        ('partner.department', 'Department (部门)'),
    ], string='Model', required=True)

    hub_name = fields.Char(
        string='Hub Name',
        required=True,
        help='Exact name of the record on the Hub server'
    )

    spoke_name = fields.Char(
        string='Spoke Name',
        required=True,
        help='Exact name of the matching record on this Spoke server. '
             'Leave same as Hub Name if names are identical.'
    )

    active = fields.Boolean(
        string='Active',
        default=True,
        help='Uncheck to disable this mapping without deleting it'
    )

    notes = fields.Char(
        string='Notes',
        help='Optional notes about this mapping'
    )

    is_name_match = fields.Boolean(
        string='Name Match',
        compute='_compute_is_name_match',
        store=True,
        help='Green if Hub Name equals Spoke Name (no translation needed)'
    )

    @api.depends('hub_name', 'spoke_name')
    def _compute_is_name_match(self):
        for rec in self:
            rec.is_name_match = (rec.hub_name == rec.spoke_name)

    _sql_constraints = [
        ('unique_mapping', 'UNIQUE(config_id, model_name, hub_name)',
         'A mapping for this Hub name already exists for this model and config.'),
    ]

    def action_auto_generate(self):
        """
        Auto-generate mapping entries by fetching all records from Hub
        for all supported models, creating entries with hub_name = spoke_name.
        Existing entries are not overwritten.
        Called from the button on sync.central.config form.
        """
        config = self.env.context.get('active_config_id') or self.mapped('config_id')[:1]
        if not config:
            raise UserError(_('No sync configuration found.'))
        config._auto_generate_mappings()
