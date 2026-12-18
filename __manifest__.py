{
    "name": "Invoice Change Impact Preview",
    "version": "19.0.1.0.0",
    "category": "Accounting",
    "summary": "Preview the impact of proposed vendor bill changes",
    "depends": ["account", "purchase"],
    "data": [
        "security/ir.model.access.csv",
        "wizard/invoice_impact_wizard_views.xml",
        "views/account_move_views.xml"
    ],
    "installable": True,
    "application": False,
    "license": "LGPL-3"
}
