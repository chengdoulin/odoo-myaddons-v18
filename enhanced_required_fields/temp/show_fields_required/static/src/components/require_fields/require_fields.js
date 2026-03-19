/** @odoo-module **/

import { patch } from "@web/core/utils/patch";
import { FormLabel } from "@web/views/form/form_label";
import { evaluateBooleanExpr } from "@web/core/py_js/py";

patch(FormLabel.prototype, {

    get className() {
        let classes = super.className;

        const { class: _class, fieldInfo, name, record } = this.props;
        const required = evaluateBooleanExpr(fieldInfo.required, record.evalContextWithVirtualIds);

        if (required) {
            classes += " o_required_modifier";
        }
        return classes;
    }

});