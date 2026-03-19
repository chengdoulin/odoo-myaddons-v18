# -*- coding: utf-8 -*-
# Copyright 2024 Kian
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).

from odoo import _, api, fields, models


class PartnerRequiredField(models.Model):
    _name = "partner.required.field"
    _description = "Partner Required Field Configuration"
    _order = "sequence, name"

    name = fields.Char(string="Field Label", required=True, translate=True)
    field_name = fields.Selection(
        selection="_get_partner_field_selection",
        string="Technical Field Name",
        required=True,
        help="Select the field from res.partner model"
    )
    sequence = fields.Integer(string="Sequence", default=10)
    active = fields.Boolean(default=True)
    description = fields.Text(string="Description", translate=True)
    
    _sql_constraints = [
        ('field_name_unique', 'UNIQUE(field_name)', 'Field name must be unique!')
    ]
    
    @api.model
    def _get_partner_field_selection(self):
        """Get all fields from res.partner model for selection"""
        partner_model = self.env['res.partner']
        partner_fields = partner_model.fields_get()
        
        # Create selection list: [(field_name, field_label), ...]
        # Filter out some technical fields that shouldn't be required
        excluded_fields = [
            'id', 'create_date', 'create_uid', 'write_date', 'write_uid',
            '__last_update', 'display_name', 'message_ids', 'message_follower_ids',
            'message_partner_ids', 'message_channel_ids', 'activity_ids',
            'message_attachment_count', 'message_has_error', 'message_has_error_counter',
            'message_has_sms_error', 'message_needaction', 'message_needaction_counter',
            'message_unread', 'message_unread_counter', 'website_message_ids',
            'review_ids', 'rejected', 'validated', 'need_validation',
            'can_review', 'has_comment', 'next_review',
        ]
        
        selection = []
        for field_name, field_info in sorted(partner_fields.items(), key=lambda x: x[1].get('string', '')):
            if field_name not in excluded_fields:
                field_label = field_info.get('string', field_name)
                # Add field type info for clarity
                field_type = field_info.get('type', '')
                if field_type in ['many2one', 'many2many', 'one2many']:
                    field_label = f"{field_label} ({field_type})"
                selection.append((field_name, field_label))
        
        return selection
    
    @api.onchange('field_name')
    def _onchange_field_name(self):
        """Auto-fill name field when field_name is selected"""
        if self.field_name and not self.name:
            partner_fields = self.env['res.partner'].fields_get([self.field_name])
            if self.field_name in partner_fields:
                field_info = partner_fields[self.field_name]
                self.name = field_info.get('string', self.field_name)
