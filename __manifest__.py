{
    "name": "Mobile 2000 - Retail Branch & POS Integration",
    "version": "20.0.1.1.0",
    "category": "Point of Sale",
    "summary": "Provisions Mobile 2000 - Retail Branch 01 (BR01) with Warehouse, Automated Inventory Valuation, Retail Store BR01 POS, and Accounting.",
    "description": """
Mobile 2000 Retail Branch Setup (Odoo 20)
=======================================
- Configures 'Mobile 2000 - Retail Branch 01' as a native sub-company (Branch).
- Sets up dedicated Warehouse 'Mobile 2000 - BR01 Warehouse' (BR01) with real-time POS stock deduction.
- Enables Anglo-Saxon Accounting and Automated Inventory Valuation (AVCO).
- Provisions Branch-scoped Journals (POSC, CSH1, PBNK1, BILL), Payment Methods (Cash, Card), and POS Shop (Retail Store BR01).
- Isolates Branch Cashier/Manager access while allowing HQ consolidated reporting.
    """,
    "author": "Mobile 2000 ERP Team",
    "license": "LGPL-3",
    "depends": [
        "point_of_sale",
        "stock",
        "purchase",
        "account",
    ],
    "data": [
        "data/branch_data.xml",
        "security/branch_security.xml",
    ],
    "post_init_hook": "post_init_setup_branch",
    "installable": True,
    "application": False,
}
