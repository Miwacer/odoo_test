from odoo import models, fields, api, _
from odoo.exceptions import ValidationError


class EquipmentCategory(models.Model):
    _name = "equipment.category"
    _description = "Equipment Category"

    name = fields.Char(required=True)
    description = fields.Text()
    parent_id = fields.Many2one("equipment.category", string="Parent Category")
    equipment_ids = fields.One2many("equipment.equipment", "category_id")
    equipment_count = fields.Integer(compute="_compute_equipment_count")

    @api.depends("equipment_ids")
    def _compute_equipment_count(self):
        for reg in self:
            reg.equipment_count = len(reg.equipment_ids)


class Equipment(models.Model):
    _name = "equipment.equipment"
    _description = "Equipment"

    name = fields.Char(required=True)
    serial_number = fields.Char(required=True)
    category_id = fields.Many2one("equipment.category", required=True)
    responsible_id = fields.Many2one("res.users", string="Responsible")
    date_in_service = fields.Date(default=fields.Date.context_today)
    state = fields.Selection(
        [
            ("in_use", "In Use"),
            ("maintenance", "Maintenance"),
            ("scrapped", "Scrapped"),
        ],
        default="in_use",
    )

    request_ids = fields.One2many("maintenance.request", "equipment_id")
    active_requests_count = fields.Integer(compute="_compute_active_requests")

    @api.depends("request_ids.state")
    def _compute_active_requests(self):
        for reg in self:
            reg.active_requests_count = len(
                reg.request_ids.filtered(lambda r: r.state in ["draft", "in_progress"])
            )

    def unlink(self):
        for reg in self:
            if reg.request_ids or self.env["maintenance.history"].search(
                [("equipment_id", "=", reg.id)]
            ):
                raise ValidationError(
                    "Cannot delete equipment with requests or history!"
                )
        return super().unlink()


class MaintenanceRequest(models.Model):
    _name = "maintenance.request"
    _description = "Maintenance Request"
    _inherit = ["mail.thread"]

    name = fields.Char(string="Reference", readonly=True, default="/")
    equipment_id = fields.Many2one("equipment.equipment", required=True)
    responsible_id = fields.Many2one("res.users", string="Assigned to")
    description = fields.Text()
    priority = fields.Selection(
        [("0", "Low"), ("1", "Normal"), ("2", "High")], default="1"
    )
    date_planned = fields.Date()

    state = fields.Selection(
        [
            ("draft", "Draft"),
            ("in_progress", "In Progress"),
            ("done", "Done"),
            ("cancelled", "Cancelled"),
        ],
        default="draft",
        tracking=True,
    )

    @api.model
    def create(self, vals):
        if vals.get("name", "/") == "/":
            vals["name"] = (
                self.env["ir.sequence"].next_by_code("maintenance.request") or "/"
            )
        return super().create(vals)

    def action_done(self):
        for reg in self:
            reg.state = "done"
            self.env["maintenance.history"].create(
                {
                    "equipment_id": reg.equipment_id.id,
                    "description": reg.description,
                    "responsible_id": reg.responsible_id.id,
                    "date_start": reg.create_date,
                    "date_end": fields.Datetime.now(),
                }
            )

    @api.model
    def get_dashboard_stats(self):
        """JS дашборд"""
        return {
            "total_equip": self.env["equipment.equipment"].search_count([]),
            "open_requests": self.search_count(
                [("state", "in", ["draft", "in_progress"])]
            ),
            "overdue_requests": self.search_count(
                [
                    ("date_planned", "<", fields.Date.today()),
                    ("state", "not in", ["done", "cancelled"]),
                ]
            ),
        }


class MaintenanceHistory(models.Model):
    _name = "maintenance.history"
    _description = "Maintenance History"

    equipment_id = fields.Many2one("equipment.equipment", readonly=True)
    description = fields.Text(readonly=True)
    responsible_id = fields.Many2one("res.users", readonly=True)
    date_start = fields.Datetime(readonly=True)
    date_end = fields.Datetime(readonly=True)
