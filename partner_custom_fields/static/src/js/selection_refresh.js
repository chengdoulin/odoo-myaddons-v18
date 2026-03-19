/** @odoo-module **/

import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";

// Auto-refresh selection fields when options are created
const selectionRefreshService = {
    dependencies: ["rpc"],
    
    start(env, { rpc }) {
        // Listen for model changes that affect selection options
        const originalCall = rpc.call;
        
        rpc.call = function(route, params) {
            const result = originalCall.apply(this, arguments);
            
            // Check if this is a create/write/unlink operation on selection option models
            if (params && params.model && params.model.includes('.option')) {
                // Trigger a refresh of selection fields after a short delay
                setTimeout(() => {
                    // Find all selection fields and trigger a refresh
                    const selectionFields = document.querySelectorAll('select[name*="pattern"], select[name*="expectation"], select[name*="source"], select[name*="mile"]');
                    selectionFields.forEach(field => {
                        if (field.dispatchEvent) {
                            field.dispatchEvent(new Event('change', { bubbles: true }));
                        }
                    });
                }, 500);
            }
            
            return result;
        };
        
        return {};
    },
};

registry.category("services").add("selection_refresh", selectionRefreshService);