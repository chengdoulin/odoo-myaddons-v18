# -*- coding: utf-8 -*-
from odoo import models, fields, api, tools


class AllClientsViewer(models.Model):
    """
    SQL View model to show all clients across all companies.
    This bypasses Odoo's multi-company record rules.
    """
    _name = 'all.clients.viewer'
    _description = 'All Clients Viewer (Cross-Company)'
    _auto = False  # This is a SQL view, not a real table
    _order = 'name'
    
    # Fields matching the SQL query
    partner_id = fields.Many2one('res.partner', string='Partner', readonly=True)
    name = fields.Char(string='Company Name', readonly=True)
    ref = fields.Char(string='Reference', readonly=True)
    country_id = fields.Many2one('res.country', string='Country', readonly=True)
    country_name_zh = fields.Char(string='Country (CN)', readonly=True)
    country_name_en = fields.Char(string='Country (EN)', readonly=True)
    company_id = fields.Many2one('res.company', string='Company', readonly=True)
    company_name = fields.Char(string='Company Name', readonly=True)
    team_names = fields.Char(string='Sales Teams', readonly=True)
    
    def init(self):
        """Create or replace the SQL view"""
        tools.drop_view_if_exists(self.env.cr, self._table)
        self.env.cr.execute("""
            CREATE OR REPLACE VIEW %s AS
            SELECT 
                t1.id as id,
                t1.id as partner_id,
                t1.name as name,
                t1.ref as ref,
                t1.country_id as country_id,
                t2.name ->> 'zh_CN' as country_name_zh,
                t2.name ->> 'en_US' as country_name_en,
                t1.company_id as company_id,
                CASE t1.company_id 
                    WHEN 1 THEN 'KHK'
                    WHEN 2 THEN 'KCHK'
                END as company_name,
                STRING_AGG(s2.name ->> 'en_US', ', ' ORDER BY s2.name ->> 'en_US') as team_names
            FROM res_partner t1
            LEFT JOIN res_country t2 ON t1.country_id = t2.id
            LEFT JOIN simple_customer_care_partner_team_rel s1 ON t1.id = s1.partner_id
            LEFT JOIN crm_team s2 ON s1.team_id = s2.id
            WHERE t1.parent_id IS NULL 
              AND t1.is_company = TRUE
              AND t1.is_customer = TRUE
              AND t1.active = TRUE
            GROUP BY 
                t1.id, 
                t1.name,
                t1.ref,
                t1.country_id,
                t2.name ->> 'zh_CN',
                t2.name ->> 'en_US',
                t1.company_id
        """ % self._table)
