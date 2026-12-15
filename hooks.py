def _find_or_create_account(branch_env, branch, code, name, account_type):
    Account = branch_env["account.account"]
    acc = Account.search([
        ("code", "=", code),
        ("company_ids", "in", [branch.id]),
    ], limit=1)
    if not acc:
        acc = Account.create({
            "code": code,
            "name": name,
            "account_type": account_type,
            "company_ids": [(4, branch.id)],
        })
    return acc


def _find_or_create_journal(branch_env, branch, code, name, journal_type, default_account=False):
    Journal = branch_env["account.journal"]
    journal = Journal.search([
        ("code", "=", code),
        ("company_id", "=", branch.id),
    ], limit=1)
    if not journal:
        vals = {
            "name": name,
            "code": code,
            "type": journal_type,
            "company_id": branch.id,
        }
        if default_account:
            vals["default_account_id"] = default_account.id
        journal = Journal.create(vals)
    return journal


def post_init_setup_branch(env):
    """Provision Mobile 2000 - Retail Branch 01 Warehouse, Accounting, and POS."""
    parent = env.ref("base.main_company")
    if parent.name in ("My Company", "YourCompany", ""):
        parent.name = "Mobile 2000"
    parent.anglo_saxon_accounting = True

    branch = env.ref("mobile2000_retail_branch.company_mobile2000_branch_01")
    branch.currency_id = parent.currency_id
    branch.country_id = parent.country_id

    # Operate strictly in Mobile 2000 - Retail Branch 01 context
    branch_env = env(context=dict(env.context, allowed_company_ids=[branch.id]))

    # 1. Accounts for Automated Valuation & POS
    acc_stock_val = _find_or_create_account(branch_env, branch, "140100", "Stock in Hand (Asset)", "asset_current")
    acc_stock_in = _find_or_create_account(branch_env, branch, "140110", "Stock Interim - Received (BR01)", "liability_current")
    acc_stock_out = _find_or_create_account(branch_env, branch, "140120", "Stock Interim - Delivered (BR01)", "liability_current")
    acc_income = _find_or_create_account(branch_env, branch, "400100", "Direct Income (Sales)", "income")
    acc_cogs = _find_or_create_account(branch_env, branch, "500100", "Purchase Stock / COGS", "expense_direct_cost")
    acc_cash = _find_or_create_account(branch_env, branch, "101100", "Cash (BR01)", "asset_cash")
    acc_card = _find_or_create_account(branch_env, branch, "101200", "Bank (Card) (BR01)", "asset_current")

    # 2. Product Category (Perpetual / Automated + AVCO)
    Category = branch_env["product.category"]
    category = Category.search([("name", "=", "Mobile 2000 - Retail Devices")], limit=1)
    if not category:
        Category.create({
            "name": "Mobile 2000 - Retail Devices",
            "property_cost_method": "average",
            "property_valuation": "real_time",
            "property_stock_valuation_account_id": acc_stock_val.id,
            "property_stock_account_input_categ_id": acc_stock_in.id,
            "property_stock_account_output_categ_id": acc_stock_out.id,
            "property_account_income_categ_id": acc_income.id,
            "property_account_expense_categ_id": acc_cogs.id,
        })

    # 3. Branch Warehouse (Mobile 2000 - BR01 Warehouse | Short Name: BR01)
    Warehouse = branch_env["stock.warehouse"]
    warehouse = Warehouse.search([
        ("code", "=", "BR01"),
        ("company_id", "=", branch.id),
    ], limit=1)
    if not warehouse:
        warehouse = Warehouse.create({
            "name": "Mobile 2000 - BR01 Warehouse",
            "code": "BR01",
            "company_id": branch.id,
        })

    # 4. Branch-Scoped Journals (Matching Section 3.2 & Live Screenshots)
    j_pos_sales = _find_or_create_journal(branch_env, branch, "POSC", "Point of Sale Closing", "sale")
    _find_or_create_journal(branch_env, branch, "BILL", "Vendor Bills", "purchase")
    j_cash = _find_or_create_journal(branch_env, branch, "CSH1", "Cash", "cash", acc_cash)
    j_card = _find_or_create_journal(branch_env, branch, "PBNK1", "Bank", "bank", acc_card)

    # 5. POS Payment Methods (Cash -> CSH1, Card -> PBNK1)
    PM = branch_env["pos.payment.method"]
    pm_cash = PM.search([("name", "=", "Cash"), ("company_id", "=", branch.id)], limit=1)
    if not pm_cash:
        pm_cash = PM.create({
            "name": "Cash",
            "is_cash_count": True,
            "journal_id": j_cash.id,
            "company_id": branch.id,
        })

    pm_card = PM.search([("name", "=", "Card"), ("company_id", "=", branch.id)], limit=1)
    if not pm_card:
        pm_card = PM.create({
            "name": "Card",
            "is_cash_count": False,
            "journal_id": j_card.id,
            "company_id": branch.id,
        })

    # 6. Branch POS Shop (Retail Store BR01)
    PosConfig = branch_env["pos.config"]
    pos_config = PosConfig.search([
        ("name", "=", "Retail Store BR01"),
        ("company_id", "=", branch.id),
    ], limit=1)
    if not pos_config:
        PosConfig.create({
            "name": "Retail Store BR01",
            "company_id": branch.id,
            "picking_type_id": warehouse.pos_type_id.id,
            "journal_id": j_pos_sales.id,
            "invoice_journal_id": j_pos_sales.id,
            "cash_control": True,
            "payment_method_ids": [(6, 0, [pm_cash.id, pm_card.id])],
        })
