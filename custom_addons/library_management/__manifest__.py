{
    "name": "Library Management",
    "version": "19.0.1.0.0",
    "summary": "Manage library books and borrowing",
    "description": """
        A custom application for managing a library
    """,
    "author": "Lee Sam Chong",
    "category": "Services",
    "depends": ["base", "mail", "web"],
    "data": [
        "security/library_security.xml",
        "security/ir.model.access.csv",
        "views/library_book_views.xml",
        "views/library_author_views.xml",
        "views/library_category_views.xml",
        "views/library_loan_views.xml",
        "data/library_sequence.xml",
        "data/library_cron.xml",
        "reports/library_loan_report.xml",
        "views/library_dashboard_views.xml"
    ],

    "assets": {
        "web.assets_backend": [
            "library_management/static/src/js/library_dashboard.js",
            "library_management/static/src/xml/library_dashboard.xml",
        ]
    },

    "installable": True,
    "application": True,
    "license": "LGPL-3"
}