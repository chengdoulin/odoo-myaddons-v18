/** @odoo-module **/

import { patch } from "@web/core/utils/patch";
import { FormLabel } from "@web/views/form/form_label";
import { evaluateBooleanExpr } from "@web/core/py_js/py";

/**
 * Enhanced Required Fields Module
 * 
 * This module enhances the visual indication of required fields in Odoo form views
 * by patching the FormLabel component to add a CSS class for required fields.
 * 
 * @module enhanced_required_fields.RequiredFieldEnhancer
 */

patch(FormLabel.prototype, {

    /**
     * Override className getter to add o_required_modifier class for required fields
     */
    get className() {
        let classes = super.className;

        const { fieldInfo, record } = this.props;
        
        // Evaluate if field is required based on field info and record context
        const required = evaluateBooleanExpr(fieldInfo.required, record.evalContextWithVirtualIds);

        if (required) {
            classes += " o_required_modifier";
        }
        
        return classes;
    }

});
