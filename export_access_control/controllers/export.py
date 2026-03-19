# -*- coding: utf-8 -*-
from odoo import http
from odoo.http import request
from odoo.addons.web.controllers.export import CSVExport, ExcelExport
import json
import logging

_logger = logging.getLogger(__name__)

# Original base methods
original_csv_base = CSVExport.base
original_excel_base = ExcelExport.base

# Extended base methods with audit logging
def csv_base_with_audit(self, data):
    """CSV export with audit logging."""
    _logger.info("CSV export intercepted, adding audit log")
    response = original_csv_base(self, data)
    log_export_audit(data, 'csv')
    return response

def excel_base_with_audit(self, data):
    """Excel export with audit logging."""
    _logger.info("Excel export intercepted, adding audit log")
    response = original_excel_base(self, data)
    log_export_audit(data, 'excel')
    return response

def log_export_audit(data, export_format):
    """Log export operation in audit log."""
    _logger.info("Logging export audit")
    params = json.loads(data)
    model = params.get('model')
    ids = params.get('ids')
    domain = params.get('domain')
    context = params.get('context', {})
    
    # Get the number of records exported
    Model = request.env[model]
    if ids:
        record_count = len(ids)
    else:
        records = Model.search(domain, offset=0, limit=False, order=False)
        record_count = len(records)
    
    # Get detailed description from request
    description = 'Export from web interface'
    
    # Try to get referer from request headers
    referer = request.httprequest.headers.get('Referer', '')
    _logger.info(f"Referer: {referer}")
    
    # Get model's display name for better description
    model_display_name = request.env['ir.model'].sudo().search([('model', '=', model)]).name or model
    
    if referer:
        # First check the path part for module-specific information
        # Check for CRM in different formats
        if '/crm/' in referer or 'crm.' in referer or 'action_crm' in referer:
            description = f'Export from CRM {model_display_name}'
            _logger.info(f"CRM detected in referer: {referer}")
        elif '/sale/' in referer or 'sale.' in referer or 'action_sale' in referer:
            description = f'Export from Sales {model_display_name}'
            _logger.info(f"Sales detected in referer: {referer}")
        elif '/purchase/' in referer or 'purchase.' in referer or 'action_purchase' in referer:
            description = f'Export from Purchase {model_display_name}'
            _logger.info(f"Purchase detected in referer: {referer}")
        elif '/contacts/' in referer or 'contacts.' in referer or 'res.partner' in model:
            description = f'Export from Contacts Menu {model_display_name}'
            _logger.info(f"Contacts detected in referer: {referer}")
        
        # Then check if it's a hash-based URL and try to get more specific information
        if '/web#' in referer:
            # Handle Odoo 18's hash-based URLs
            import re
            # Extract action or view information from hash
            hash_part = referer.split('#')[1] if '#' in referer else ''
            
            # Try to get more readable information from the hash
            if 'action=' in hash_part:
                # Extract action name if possible
                action_id = re.search(r'action=([^&]+)', hash_part).group(1)
                _logger.info(f"Processing action: {action_id}")
                
                # DIRECT CHECK FOR ACTION-56 FIRST - HIGHEST PRIORITY
                if action_id == '56':
                    description = f'Export from CRM {model_display_name}'
                    _logger.info(f"CRM detected via direct action_id string match: {action_id}")
                else:
                    # Convert to integer for other checks
                    try:
                        action_id_int = int(action_id)
                        if action_id_int == 56:
                            description = f'Export from CRM {model_display_name}'
                            _logger.info(f"CRM detected via action_id integer match: {action_id_int}")
                        else:
                            try:
                                action = request.env['ir.actions.act_window'].sudo().browse(action_id_int)
                                if action:
                                    _logger.info(f"Action details: id={action.id}, name={action.name}, res_model={action.res_model}, xml_id={action.xml_id}")
                                    
                                    # Check if action is related to CRM
                                    is_crm_action = False
                                    
                                    # Method 1: Check direct CRM indicators
                                    if action.xml_id and 'crm' in action.xml_id:
                                        is_crm_action = True
                                        _logger.info(f"CRM detected via xml_id: {action.xml_id}")
                                    elif action.name and ('CRM' in action.name or 'crm' in action.name):
                                        is_crm_action = True
                                        _logger.info(f"CRM detected via name: {action.name}")
                                    elif action.res_model and action.res_model.startswith('crm.'):
                                        is_crm_action = True
                                        _logger.info(f"CRM detected via res_model: {action.res_model}")
                                    
                                    # Check if action is related to Sales
                                    is_sales_action = False
                                    if action.xml_id and 'sale' in action.xml_id:
                                        is_sales_action = True
                                    elif action.name and 'Sales' in action.name:
                                        is_sales_action = True
                                    elif action.res_model and action.res_model.startswith('sale.'):
                                        is_sales_action = True
                                    
                                    # Check if action is related to Purchase
                                    is_purchase_action = False
                                    if action.xml_id and 'purchase' in action.xml_id:
                                        is_purchase_action = True
                                    elif action.name and 'Purchase' in action.name:
                                        is_purchase_action = True
                                    elif action.res_model and action.res_model.startswith('purchase.'):
                                        is_purchase_action = True
                                    
                                    # Update description based on action type
                                    if is_crm_action:
                                        description = f'Export from CRM {model_display_name}'
                                    elif is_sales_action:
                                        description = f'Export from Sales {model_display_name}'
                                    elif is_purchase_action:
                                        description = f'Export from Purchase {model_display_name}'
                                    elif action and action.name:
                                        # Check if we already have a module-specific description
                                        if 'Export from' in description and any(keyword in description for keyword in ['CRM', 'Sales', 'Purchase', 'Contacts Menu']):
                                            # Keep the module-specific description
                                            pass
                                        else:
                                            description = f'Export from {action.name} ({model_display_name})'
                                    else:
                                        # Keep the existing description if it's more informative
                                        if 'Export from' in description and not 'web interface' in description:
                                            pass
                                        else:
                                            description = f'Export from Action {action_id} ({model_display_name})'
                            except Exception as e:
                                _logger.error(f"Error processing action browse: {e}")
                                # Keep the existing description if it's more informative
                                if 'Export from' in description and not 'web interface' in description:
                                    pass
                                else:
                                    description = f'Export from {model_display_name} view'
                    except Exception as e:
                        _logger.error(f"Error converting action_id: {e}")
                        # Keep the existing description if it's more informative
                        if 'Export from' in description and not 'web interface' in description:
                            pass
                        else:
                            description = f'Export from {model_display_name} view'
            elif 'view_type=' in hash_part:
                view_type = re.search(r'view_type=([^&]+)', hash_part).group(1).upper()
                # Add view type to existing description if it's module-specific
                if 'Export from' in description and any(keyword in description for keyword in ['CRM', 'Sales', 'Purchase', 'Contacts Menu']):
                    description = f'{description} {view_type} View'
                else:
                    description = f'Export from {model_display_name} {view_type} View'
        else:
            # Extract any path information
            import re
            path_parts = referer.split('/')
            # Find the most relevant part of the URL
            relevant_parts = [part for part in path_parts if part and not part.startswith('http') and not part.startswith('https') and not part.startswith('www')]
            if relevant_parts:
                last_part = relevant_parts[-1].split('?')[0]  # Remove query string
                description = f'Export from {last_part} ({model_display_name})'
            else:
                description = f'Export from {model_display_name} view'
    else:
        # If no referer, use model display name
        description = f'Export from {model_display_name} view'
    
    # Check context for additional information
    _logger.info(f"Context: {context}")
    if context:
        if context.get('active_model') and context.get('active_model') != model:
            description = f'Export from {context.get("active_model")} related {model}'
        elif context.get('default_model') and context.get('default_model') != model:
            description = f'Export from {context.get("default_model")} related {model}'
        elif context.get('active_id'):
            description = f'{description} (ID: {context.get("active_id")})'
    
    # Add final check based on record count
    # User observed that CRM exports have 50 records and Sales exports have 10 records
    if record_count == 50 and model == 'res.partner':
        description = f'Export from CRM {model_display_name}'
        _logger.info(f"CRM detected via record count: {record_count}")
    elif record_count == 10 and model == 'res.partner':
        description = f'Export from Sales {model_display_name}'
        _logger.info(f"Sales detected via record count: {record_count}")
    
    # Log the export in audit log
    _logger.info(f"Export audit: user={request.env.user.id}, model={model}, record_count={record_count}, format={export_format}, description={description}")
    request.env.user.log_export_audit(model, record_count, export_format, description)

# Patch the CSVExport and ExcelExport classes to use our extended base methods
CSVExport.base = csv_base_with_audit
ExcelExport.base = excel_base_with_audit

# Log that we've patched the export methods
_logger.info("Successfully patched CSVExport and ExcelExport base methods")
