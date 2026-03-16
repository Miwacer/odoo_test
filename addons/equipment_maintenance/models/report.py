from odoo import models, fields, tools


class MaintenanceReport(models.Model):
    _name = "maintenance.report"
    _auto = False

    category_id = fields.Many2one("equipment.category", readonly=True)
    total_equip = fields.Integer(readonly=True)
    total_requests = fields.Integer(readonly=True)
    done_requests = fields.Integer(readonly=True)

    def init(self):
        tools.drop_view_if_exists(self.env.cr, self._table)
        self.env.cr.execute(
            """
        CREATE OR REPLACE VIEW %s AS (
            SELECT 
                min(c.id) as id,
                c.id as category_id,
                count(distinct e.id) as total_equip,
                count(distinct r.id) as total_requests,
                count(distinct CASE WHEN r.state = 'done' THEN r.id END) as done_requests
            FROM equipment_category c
            LEFT JOIN equipment_equipment e ON c.id = e.category_id
            LEFT JOIN maintenance_request r ON e.id = r.equipment_id
            GROUP BY c.id
        )"""
            % self._table.replace(".", "_")
        )
