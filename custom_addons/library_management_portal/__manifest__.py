{
    "name": "Library Customer Portal",
    "version": "19.0.1.0.0",
    "summary": "Let library members browse books and view their loans",
    "category": "Services",
    "depends": [
        "library_management",
        "portal",
    ],
    "data": [
        "security/library_portal_security.xml",
        "security/ir.model.access.csv",
        "views/library_portal_templates.xml"
    ],
    "installable": True,
    "application": False,
    "license": "LGPL-3",
}