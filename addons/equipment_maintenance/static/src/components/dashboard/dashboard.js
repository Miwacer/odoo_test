/** @odoo-module **/
import { registry } from "@web/core/registry";
import { Component, onWillStart } from "@odoo/owl";
import { useService } from "@web/core/utils/hooks";

export class MaintenanceDashboard extends Component {
    static template = "equipment_maintenance.DashboardMain";

    setup() {
        this.orm = useService("orm");
        this.stats = {};

        onWillStart(async () => {
            this.stats = await this.orm.call(
                "maintenance.request",
                "get_dashboard_stats",
                []
            );
        });
    }
}

registry.category("actions").add("maintenance_dashboard_action", MaintenanceDashboard);