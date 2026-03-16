from odoo import http
from odoo.http import request


class MaintenancePortal(http.Controller):
    @http.route(["/my/maintenance_requests"], type="http", auth="user", website=True)
    def portal_my_requests(self):
        requests = request.env["maintenance.request"].search(
            [("responsible_id", "=", request.env.user.id)]
        )
        return request.render(
            "custom_addons.portal_my_requests_template",
            {
                "requests": requests,
            },
        )
