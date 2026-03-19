# -*- coding: utf-8 -*-
from odoo import models, fields, api
from datetime import datetime


class ResPartner(models.Model):
    _inherit = 'res.partner'

    # Business Interest fields
    pain_points = fields.Text(string='Customer Pain Points')
    pricing_exp = fields.Selection(
        string='Pricing Expectation',
        selection='_get_pricing_expectation_options',
        help='Select pricing expectation'
    )
    lead_time_exp = fields.Char(string='Lead Time Expectation')
    quality_exp = fields.Selection(
        string='Quality Expectation',
        selection='_get_quality_expectation_options',
        help='Select quality expectation'
    )
    buying_pattern = fields.Selection(
        string='Buying Pattern',
        selection='_get_buying_pattern_options',
        help='Select buying pattern'
    )
    last_mile = fields.Selection(
        string='Delivery Method',
        selection='_get_last_mile_options',
        help='Select delivery method'
    )
    store_facilities = fields.Text(string='What in house facility do they have')
    store_type_trend = fields.Selection(
        string='Store Type Trend',
        selection='_get_store_type_trend_options',
        help='Select the store type trend'
    )
    decides_spec = fields.Selection(
        string='Specification Decision Maker',
        selection='_get_decides_spec_options',
        help='Select who decides in specification'
    )
    approval_process = fields.Text(string='Approval Process(if applicable)')

    # Competitor Interest fields - Group 1
    competitor_name1 = fields.Char(string='Competitor Name1')
    competitor_background1 = fields.Text(string='Competitor background1')
    competitor_store_visit1 = fields.Text(string='Competitor Store Visit1')
    
    # Competitor Interest fields - Group 2
    competitor_name2 = fields.Char(string='Competitor Name2')
    competitor_background2 = fields.Text(string='Competitor background2')
    competitor_store_visit2 = fields.Text(string='Competitor Store Visit2')
    
    # Competitor Interest fields - Group 3
    competitor_name3 = fields.Char(string='Competitor Name3')
    competitor_background3 = fields.Text(string='Competitor background3')
    competitor_store_visit3 = fields.Text(string='Competitor Store Visit3')
    
    # Legacy fields - kept for backward compatibility during migration
    competitor_name = fields.Char(string='Competitor Name (Legacy)', help='Deprecated: Use competitor_name1 instead')
    competitor_backgroud = fields.Char(string='Competitor Background (Legacy)', help='Deprecated: Use competitor_background1 instead')
    store_visit_date = fields.Date(string='Store Visit Date (Legacy)', help='Deprecated: Use competitor_store_visit1 instead')
    
    # Department field
    department_id = fields.Many2one('partner.department', string='Department', help='Partner Department')
    
    # Social Media Link field (for individual contacts only)
    social_media_link = fields.Text(string='Social Media Link', help='Social media profile links')
    
    # Vertical field (Many2many to allow multiple vertical selection) - company-specific
    vertical_ids = fields.Many2many(
        'vertical.option',
        'partner_vertical_rel',
        'partner_id',
        'vertical_id',
        string='Vertical',
        help='Select vertical options'
    )
    
    # Existing Brand Serving field (Many2many to allow multiple brand selection)
    existingbrand_ids = fields.Many2many(
        'product.brand',
        'partner_brand_rel',
        'partner_id',
        'brand_id',
        string='Existing Brand Serving',
        help='Select existing brands being served'
    )
    
    # Port of Discharge field - company-specific
    port_of_discharge = fields.Char(string='Port of Discharge', help='Port where goods arrive at destination')
    
    # Deprecated field - kept for backward compatibility during migration
    existingbrand = fields.Char(
        string='Existing Brand / Client Serving (Old)',
        help='Deprecated: Use existingbrand_ids instead',
        compute='_compute_existingbrand',
        store=False
    )
    
    # Company-specific fields
    registered_address = fields.Text(string='Registered Address', help='Official registered address of the company')
    business_registration_no = fields.Char(string='Business Registration No', help='Business registration number of the company')
    market_listed_quote = fields.Char(string='Market listed and trading quote (if applicable)', help='Market listed and trading quote (if applicable)')
    
    # Year fields
    open_for_business = fields.Selection(
        string='Open For Business',
        selection='_get_year_selection',
        help='Year of company opening'
    )
    years_in_operation = fields.Integer(
        string='Years in Operation',
        compute='_compute_years_in_operation',
        store=True,
        help='Calculated years in operation based on current year minus opening year'
    )
    
    # Secondary email field
    email2 = fields.Char(string='Alternate Email', help='Alternate email address')
    
    # Opportunity Management fields
    opportunities_products = fields.Text(string='Opportunities', help='Always write the latest content at the top of the feed/list')
    sales_pipeline_forecast = fields.Text(string='Sales Pipeline Forecast', help='Always write the latest content at the top of the feed/list')
    
    # Lead Management fields
    leadsources = fields.Selection(
        string='Lead Source',
        selection='_get_lead_source_options',
        help='Select lead source'
    )
    leadsource_introducer = fields.Char(
        string='Referred By',
        help='Name of the person who referred the lead'
    )
    leadsource_other_detail = fields.Char(
        string='Other Source Detail',
        help='Details about other lead source'
    )
    
    # Deprecated fields - kept for backward compatibility during migration
    opportunities_value = fields.Float(string='Opportunities Value (Legacy)', help='Deprecated: Field removed in v1.5.0')
    opportunities_closing_stage = fields.Char(string='Closing Stage (Legacy)', help='Deprecated: Field removed in v1.5.0')
    quotation_details_history = fields.Text(string='Quotation Details & History (Legacy)', help='Deprecated: Field removed in v1.5.0')
    potential_growth = fields.Text(string='Potential Growth Opportunities (Legacy)', help='Deprecated: Field removed in v1.5.0')
    
    # Pricing & Terms Management fields
    discounts_negotiations = fields.Text(string='Discounts or Negotiations', help='Discount and negotiation history')
    
    # Credit & Risk Monitoring fields
    credit_assess_summary = fields.Text(string='Credit Assess Summary', help='Credit assessment summary')
    credit_documents = fields.Many2many(
        'ir.attachment',
        'partner_credit_document_rel',
        'partner_id',
        'attachment_id',
        string='Attachment(s)',
        help='Upload Documents'
    )
    
    # Deprecated fields - kept for backward compatibility during migration
    customer_behavior = fields.Text(string='Customer Behavior (Legacy)', help='Deprecated: Field removed in v1.6.0')
    buying_preference = fields.Char(string='Buying Preference (Legacy)', help='Deprecated: Field removed in v1.6.0')
    pricing_history = fields.Text(string='Pricing History (Legacy)', help='Deprecated: Field removed in v1.6.0')
    decision_maker_mapping = fields.Text(string='Decision-maker Mapping (Legacy)', help='Deprecated: Field removed in v1.6.0')
    payment_status_aging = fields.Text(string='Payment Status & Aging (Legacy)', help='Deprecated: Field removed in v1.6.0')
    risk_level = fields.Selection([
        ('low', 'Low Risk'),
        ('medium', 'Medium Risk'),
        ('high', 'High Risk'),
        ('critical', 'Critical Risk')
    ], string='Risk Level (Legacy)', help='Deprecated: Use credit_assess_summary instead')
    
    @api.depends('existingbrand_ids')
    def _compute_existingbrand(self):
        """Compute old field from new many2many field for backward compatibility"""
        for partner in self:
            if partner.existingbrand_ids:
                partner.existingbrand = ', '.join(partner.existingbrand_ids.mapped('name'))
            else:
                partner.existingbrand = ''
    
    def _get_last_mile_options(self):
        try:
            options = self.env['last.mile.option'].search_read([], ['id', 'name'])
            return [(str(option['id']), option['name']) for option in options] if options else []
        except Exception as e:
            return []
        
    def _get_store_type_trend_options(self):
        try:
            options = self.env['store.type.trend.option'].search_read([], ['id', 'name'])
            return [(str(option['id']), option['name']) for option in options] if options else []
        except Exception as e:
            return []
        
    def _get_decides_spec_options(self):
        try:
            options = self.env['decides.spec.option'].search_read([], ['id', 'name'])
            return [(str(option['id']), option['name']) for option in options] if options else []
        except Exception as e:
            return []
    
    def _get_pricing_expectation_options(self):
        try:
            options = self.env['pricing.expectation.option'].search_read([], ['id', 'name'])
            return [(str(option['id']), option['name']) for option in options] if options else []
        except Exception as e:
            return []
    
    def _get_buying_pattern_options(self):
        try:
            # Use search_read for better performance and less caching
            options = self.env['buying.pattern.option'].search_read([], ['id', 'name'])
            return [(str(option['id']), option['name']) for option in options] if options else []
        except Exception as e:
            return []
    
    def _get_quality_expectation_options(self):
        try:
            options = self.env['quality.expectation.option'].search_read([], ['id', 'name'])
            return [(str(option['id']), option['name']) for option in options] if options else []
        except Exception as e:
            return []
    
    def _get_lead_source_options(self):
        try:
            options = self.env['lead.source.option'].search_read([], ['id', 'name'])
            result = []
            for option in options:
                # 使用特殊键值来支持动态字段显示
                if option['name'].lower() in ['introduce', 'referral']:
                    result.append(('introduce', option['name']))
                elif option['name'].lower() == 'other':
                    result.append(('other', option['name']))
                else:
                    result.append((str(option['id']), option['name']))
            return result if result else []
        except Exception as e:
            return []
    
    def _get_year_selection(self):
        """Generate year selection options from current year back to 1900"""
        current_year = datetime.now().year
        years = []
        for year in range(current_year, 1899, -1):
            years.append((str(year), str(year)))
        return years
    
    @api.depends('open_for_business')
    def _compute_years_in_operation(self):
        """Calculate years in operation based on current year minus opening year"""
        current_year = datetime.now().year
        for partner in self:
            if partner.open_for_business:
                try:
                    opening_year = int(partner.open_for_business)
                    partner.years_in_operation = current_year - opening_year
                except ValueError:
                    partner.years_in_operation = 0
            else:
                partner.years_in_operation = 0