{
    "name": "Equipment Maintenance",
    "version": "1.0",
    "category": "Operations",
    "depends": ["base", "mail", "portal"],
    "data": [
        "security/security.xml",
        "security/ir.model.access.csv",
        "data/data.xml",
        "views/views.xml",
        "views/templates.xml",
    ],
    "installable": True,
    "application": True,
    "assets": {
        "web.assets_backend": [
            "equipment_maintenance/static/src/components/dashboard/dashboard.js",
            "equipment_maintenance/static/src/components/dashboard/dashboard.xml",
        ],
    },
}
