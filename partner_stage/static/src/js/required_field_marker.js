/** @odoo-module **/

import { FormController } from "@web/views/form/form_controller";
import { patch } from "@web/core/utils/patch";
import { useService } from "@web/core/utils/hooks";
import { onWillStart, onMounted } from "@odoo/owl";

/**
 * Patch FormController to add dynamic required field markers for res.partner
 */
patch(FormController.prototype, {
    setup() {
        super.setup(...arguments);
        this.orm = useService("orm");
        this.requiredFieldsCache = null;

        if (this.props.resModel === "res.partner") {
            onWillStart(async () => {
                await this._loadRequiredFields();
            });

            onMounted(() => {
                this._applyRequiredFieldMarkers();
            });
        }
    },

    /**
     * Load required fields configuration from backend
     */
    async _loadRequiredFields() {
        if (!this.props.resId) {
            return;
        }

        try {
            // Get partner data
            const partner = await this.orm.read(
                "res.partner",
                [this.props.resId],
                ["stage_id", "is_customer", "is_vendor"]
            );

            if (!partner || !partner[0] || !partner[0].stage_id) {
                return;
            }

            const stageId = partner[0].stage_id[0];
            const isCustomer = partner[0].is_customer;
            const isVendor = partner[0].is_vendor;

            // Get stage's required fields
            const stage = await this.orm.read(
                "res.partner.stage",
                [stageId],
                ["required_field_ids", "customer_required_field_ids", "vendor_required_field_ids"]
            );

            if (!stage || !stage[0]) {
                return;
            }

            // Collect all required field IDs
            let requiredFieldIds = stage[0].required_field_ids || [];
            if (isCustomer) {
                requiredFieldIds = requiredFieldIds.concat(stage[0].customer_required_field_ids || []);
            }
            if (isVendor) {
                requiredFieldIds = requiredFieldIds.concat(stage[0].vendor_required_field_ids || []);
            }

            // Remove duplicates
            requiredFieldIds = [...new Set(requiredFieldIds)];

            if (requiredFieldIds.length === 0) {
                return;
            }

            // Get field names
            const requiredFields = await this.orm.read(
                "partner.required.field",
                requiredFieldIds,
                ["field_name", "name"]
            );

            // Store field names and labels
            this.requiredFieldsCache = {};
            requiredFields.forEach(field => {
                this.requiredFieldsCache[field.field_name] = field.name;
            });
        } catch (error) {
            console.error("Error loading required fields:", error);
        }
    },

    /**
     * Apply visual markers to required fields
     */
    _applyRequiredFieldMarkers() {
        if (!this.requiredFieldsCache) {
            return;
        }

        const fieldNames = Object.keys(this.requiredFieldsCache);
        
        fieldNames.forEach(fieldName => {
            // Find field label in the form
            const fieldLabel = this.el.querySelector(`label[for*="${fieldName}"]`);
            
            if (fieldLabel && !fieldLabel.querySelector('.o_partner_stage_required')) {
                // Add marker span
                const marker = document.createElement('span');
                marker.className = 'o_partner_stage_required';
                marker.textContent = ' ⚠';
                marker.style.color = '#FF9800'; // Orange color
                marker.style.fontWeight = 'bold';
                marker.title = `Required by Partner Stage: ${this.requiredFieldsCache[fieldName]}`;
                
                fieldLabel.appendChild(marker);
            }
        });
    },

    /**
     * Override to reapply markers after record update
     */
    async onRecordSaved(record) {
        const result = await super.onRecordSaved(...arguments);
        
        if (this.props.resModel === "res.partner") {
            // Reload required fields in case stage changed
            await this._loadRequiredFields();
            this._applyRequiredFieldMarkers();
        }
        
        return result;
    },
});
