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
    lead_time_exp = fields.Date(string='Lead Time Expectation')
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
    
    # Existing Brand Serving field - simplified to text field since brand_series module not available
    existingbrand_ids = fields.Text(
        string='Existing Brand Serving',
        help='Enter existing brands being served (one per line)'
    )
    
    # Deprecated field - kept for backward compatibility during migration
    existingbrand = fields.Char(
        string='Existing Brand / Client Serving (Old)',
        help='Deprecated: Use existingbrand_ids instead'
    )
    
    # Company-specific fields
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
    lead_source = fields.Selection(
        string='Lead Source',
        selection='_get_lead_source_options',
        help='Select lead source'
    )
    
    # 介绍人字段 - 当选择 "Introduce" 时显示
    lead_referrer_name = fields.Char(
        string='This customer introduction',
        help='Fill in when Lead Source is "Introduce"'
    )
    
    # 其他来源字段 - 当选择 "Other" 时显示
    lead_other_source_detail = fields.Char(
        string='Other source detail',
        help='Fill in when Lead Source is "Other"'
    )
    
    # Deprecated fields - kept for backward compatibility during migration
    opportunities_value = fields.Float(string='Opportunities Value (Legacy)', help='Deprecated: Field removed in v1.5.0')
    opportunities_closing_stage = fields.Char(string='Closing Stage (Legacy)', help='Deprecated: Field removed in v1.5.0')
    quotation_details_history = fields.Text(string='Quotation Details & History (Legacy)', help='Deprecated: Field removed in v1.5.0')
    potential_growth = fields.Text(string='Potential Growth Opportunities (Legacy)', help='Deprecated: Field removed in v1.5.0')
    
    # Pricing & Terms Management fields
    discounts_negotiations = fields.Text(string='Discounts or Negotiations', help='Discount and negotiation history')
    
    # Credit & Risk Monitoring fields
    credit_assess_summary = fields.Selection([
        ('low', 'Low Risk'),
        ('medium', 'Medium Risk'),
        ('high', 'High Risk'),
        ('critical', 'Critical Risk')
    ], string='Credit Assess Summary', help='Credit assessment summary')
    credit_documents = fields.Many2many(
        'ir.attachment',
        'partner_credit_document_rel',
        'partner_id',
        'attachment_id',
        string='Credit Documents',
        help='Upload credit-related documents'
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
    

    
    def _get_last_mile_options(self):
        options = self.env['last.mile.option'].search([])
        return [(option.id, option.name) for option in options] if options else []
        
    def _get_store_type_trend_options(self):
        try:
            options = self.env['store.type.trend.option'].search([])
            return [(option.id, option.name) for option in options] if options else []
        except Exception as e:
            return []
        
    def _get_decides_spec_options(self):
        try:
            options = self.env['decides.spec.option'].search([])
            return [(option.id, option.name) for option in options] if options else []
        except Exception as e:
            return []
    
    def _get_pricing_expectation_options(self):
        try:
            options = self.env['pricing.expectation.option'].search([])
            return [(option.id, option.name) for option in options] if options else []
        except Exception as e:
            return []
    
    def _get_buying_pattern_options(self):
        try:
            options = self.env['buying.pattern.option'].search([])
            return [(option.id, option.name) for option in options] if options else []
        except Exception as e:
            return []
    
    def _get_quality_expectation_options(self):
        try:
            options = self.env['quality.expectation.option'].search([])
            return [(option.id, option.name) for option in options] if options else []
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
    
    def _get_lead_source_options(self):
        """Get lead source options"""
        try:
            options = self.env['lead.source.option'].search([])
            return [(option.id, option.name) for option in options] if options else []
        except Exception as e:
            # 如果模型不存在，返回默认选项
            return [
                ('introduce', 'Introduce'),
                ('other', 'Other')
            ]
    
    @api.onchange('lead_source')
    def _onchange_lead_source(self):
        """当 Lead Source 改变时，清空相关字段"""
        if self.lead_source:
            # 获取选项名称
            source_name = ''
            try:
                option = self.env['lead.source.option'].browse(self.lead_source)
                source_name = option.name if option.exists() else ''
            except:
                pass
            
            # 如果不是"Introduce"来源，清空介绍人字段
            if source_name != 'Introduce':
                self.lead_referrer_name = False
            # 如果不是"Other"来源，清空其他来源详情字段
            if source_name != 'Other':
                self.lead_other_source_detail = False
        else:
            # 如果没有选择来源，清空所有自定义字段
            self.lead_referrer_name = False
            self.lead_other_source_detail = False
    
