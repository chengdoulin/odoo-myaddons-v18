# -*- coding: utf-8 -*-

import logging
from odoo import models, fields, api, _
from odoo.exceptions import ValidationError

_logger = logging.getLogger(__name__)


class ResPartner(models.Model):
    """Extend res.partner to add official cooperation management and notification features."""
    
    _inherit = 'res.partner'

    is_official_cooperation = fields.Boolean(
        string='Is Official Cooperation',
        default=False,
        readonly=True,
        help='Indicates whether this partner is in official cooperation status'
    )
    
    cooperation_stage = fields.Selection(
        [('potential', '潜在客户'), ('official', '正式合作')],
        string='Cooperation Stage',
        compute='_compute_cooperation_stage',
        help='Current cooperation stage of the partner'
    )
    
    is_official_notification_sent = fields.Boolean(
        string='Official Notification Sent',
        default=False,
        readonly=True,
        help='Indicates whether the official cooperation notification has been sent'
    )
    
    @api.depends('is_official_cooperation')
    def _compute_cooperation_stage(self):
        """Compute cooperation stage based on is_official_cooperation flag."""
        for partner in self:
            partner.cooperation_stage = 'official' if partner.is_official_cooperation else 'potential'

    def _validate_required_fields(self):
        """
        Validate that all required fields are filled before setting official cooperation.
        Reuses partner_stage module's _check_required_fields with the 'active' stage.
        """
        self.ensure_one()
        
        # Check if partner_stage module is installed
        if 'res.partner.stage' not in self.env:
            return
        
        # Get the active/confirmed stage (same as partner_validation_required_fields module)
        active_stage = self.env.ref('partner_stage.partner_stage_active', raise_if_not_found=False)
        
        if not active_stage:
            # Fallback: find any confirmed stage
            active_stage = self.env['res.partner.stage'].search([
                ('state', '=', 'confirmed'),
                ('active', '=', True),
            ], limit=1)
        
        if not active_stage:
            _logger.warning("No active/confirmed stage found, skipping required field validation")
            return
        
        _logger.info("=== Validating required fields for partner: %s, using stage: %s ===",
                     self.name, active_stage.name)
        
        # Reuse the existing _check_required_fields method from partner_stage module
        missing_fields = self._check_required_fields(active_stage.id)
        
        _logger.info("Missing fields: %s", missing_fields)
        
        if missing_fields:
            raise ValidationError(
                _("无法设置为正式合作，以下必填字段未填写:\n\n%s") % '\n'.join(['• ' + f for f in missing_fields])
            )

    def _send_official_notification(self):
        """Send email notification to finance team using mail.template.
        Returns list of emails that were successfully sent to."""
        self.ensure_one()

        company = self.company_id if self.company_id else self.env.company
        finance_contacts = company.sudo().finance_notification_partner_ids

        if not finance_contacts:
            _logger.warning(
                "Company '%s' has no finance notification contacts configured. "
                "Skipping email notification for partner '%s'.",
                company.name, self.name
            )
            return []

        mail_template = self.env.ref(
            'partner_official_stage_notify.mail_template_official_cooperation',
            raise_if_not_found=False
        )
        if not mail_template:
            _logger.warning("Mail template not found, skipping notification for '%s'.", self.name)
            return []

        # Collect all finance contact emails
        email_list = [c.email for c in finance_contacts if c.email]
        if not email_list:
            _logger.warning(
                "Finance contacts for company '%s' have no email addresses.", company.name
            )
            return []

        email_to = ','.join(email_list)
        try:
            mail_template.send_mail(
                self.id,
                force_send=True,
                email_values={'email_to': email_to, 'recipient_ids': []},
            )
            _logger.info(
                "Official cooperation notification sent for partner '%s' to: %s",
                self.name, email_to
            )
        except Exception as e:
            _logger.error(
                "Failed to send official cooperation notification for partner '%s': %s",
                self.name, str(e)
            )
            return []

        return email_list
    
    def action_set_official_cooperation(self):
        """
        Button action to set partner to official cooperation status.
        Validates required fields, sets status, sends notification, and logs a chatter message.
        """
        self.ensure_one()
        
        # Validate required fields before setting status
        self._validate_required_fields()
        
        # Set the status
        self.write({
            'is_official_cooperation': True,
            'is_official_notification_sent': False,
        })
        
        # Send notification and get list of recipients
        sent_to = self._send_official_notification()
        
        # Mark notification as sent
        self.write({'is_official_notification_sent': True})
        
        # Post chatter message to record the action
        company = self.company_id if self.company_id else self.env.company
        finance_contacts = company.sudo().finance_notification_partner_ids
        
        if sent_to:
            recipients = ', '.join(sent_to)
            body = _(
                '<p><b>✅ 已设为正式合作</b></p>'
                '<p>客户已成功设置为正式合作状态。</p>'
                '<p>邮件通知已发送至以下财务人员：<br/><b>%s</b></p>'
            ) % recipients
        elif finance_contacts:
            names = ', '.join(finance_contacts.mapped('name'))
            body = _(
                '<p><b>✅ 已设为正式合作</b></p>'
                '<p>客户已成功设置为正式合作状态。</p>'
                '<p>⚠️ 以下财务人员未配置邮箱，邮件未能发出：<br/><b>%s</b></p>'
            ) % names
        else:
            body = _(
                '<p><b>✅ 已设为正式合作</b></p>'
                '<p>客户已成功设置为正式合作状态。</p>'
                '<p>⚠️ 公司未配置财务通知人员，邮件通知未发送。</p>'
            )
        
        self.sudo().message_post(
            body=body,
            message_type='comment',
            subtype_id=self.env.ref('mail.mt_comment').id,
        )
        self.env.cr.flush()
        
        # Return action to reload the form view
        return {
            'type': 'ir.actions.act_window',
            'res_model': 'res.partner',
            'res_id': self.id,
            'view_mode': 'form',
            'target': 'current',
        }

