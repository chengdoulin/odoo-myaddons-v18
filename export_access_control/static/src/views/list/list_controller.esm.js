/** @odoo-module **/

import { ListController } from '@web/views/list/list_controller';
import { useService } from '@web/core/utils/hooks';
import { patch } from '@web/core/utils/patch';
import { session } from '@web/session';

// Only patch if session.model_export_permissions is available
if (session.model_export_permissions) {
    patch(ListController.prototype, 'export_access_control.ListController', {
        setup() {
            super.setup();
            this.orm = useService('orm');
            this.notification = useService('notification');
        },

        async _onExportData(event) {
            const modelName = this.props.resModel;
            
            // Check if model-wise export permissions are available
            if (session.model_export_permissions) {
                const modelPermissions = session.model_export_permissions[modelName];
                
                if (modelPermissions && !modelPermissions.allow_export) {
                    this.notification.add(
                        'You do not have permission to export data from this model.',
                        {
                            type: 'danger',
                            title: 'Export Forbidden'
                        }
                    );
                    return;
                }
            }
            
            // Call the original export method
            const result = await super._onExportData(event);
            
            // Log audit if required
            if (session.model_export_permissions) {
                const modelPermissions = session.model_export_permissions[modelName];
                
                if (modelPermissions && modelPermissions.require_audit) {
                    try {
                        // Get the number of records exported
                        let recordCount = 0;
                        if (this.model.root.isDomainSelected) {
                            // If all records are selected, get the count
                            recordCount = await this.orm.call(modelName, 'search_count', [this.model.root.domain]);
                        } else {
                            // If specific records are selected, get the length
                            recordCount = this.model.root.selection.length;
                        }
                        
                        // Log the export in audit log
                        await this.orm.call('res.users', 'log_export_audit', [
                            modelName,
                            recordCount,
                            'excel', // Assuming Excel format, adjust if needed
                            'Export from list view'
                        ]);
                    } catch (error) {
                        console.error('Failed to log export audit:', error);
                    }
                }
            }
            
            return result;
        },
    });
}
