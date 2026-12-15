"""
End-to-End Transaction Flow Demonstration for Mobile 2000 (Odoo 20)
===================================================================
Aligned with the live Odoo 20 walkthrough in:
  Mobile_2000_Odoo_Retail_Branch_Architecture_and_Evidence.pdf

Run after installing `mobile2000_retail_branch`:
    odoo-bin shell -d <your_database> --no-http < mobile2000_retail_branch/scripts/demo_transaction_flow.py
"""

branch = env.ref("mobile2000_retail_branch.company_mobile2000_branch_01")
branch_env = env(context=dict(env.context, allowed_company_ids=[branch.id]))

warehouse = branch_env["stock.warehouse"].search([("code", "=", "BR01"), ("company_id", "=", branch.id)], limit=1)
category = branch_env["product.category"].search([("name", "=", "Mobile 2000 - Retail Devices")], limit=1)
pos_config = branch_env["pos.config"].search([("name", "=", "Retail Store BR01"), ("company_id", "=", branch.id)], limit=1)
journal_purchase = branch_env["account.journal"].search([("code", "=", "BILL"), ("company_id", "=", branch.id)], limit=1)
pm_cash = branch_env["pos.payment.method"].search([("name", "=", "Cash"), ("company_id", "=", branch.id)], limit=1)
pm_card = branch_env["pos.payment.method"].search([("name", "=", "Card"), ("company_id", "=", branch.id)], limit=1)
cashier = env.ref("mobile2000_retail_branch.user_mobile2000_br01_cashier")

# Create sample storable product matching Section 4 (Unit Cost = 50.00, Retail Price = 100.00)
product = branch_env["product.product"].create({
    "name": "Smartphone X1",
    "default_code": "M2K-X1",
    "type": "consu",
    "is_storable": True,
    "categ_id": category.id,
    "list_price": 100.0,
    "standard_price": 50.0,
    "taxes_id": [(5, 0, 0)],
    "available_in_pos": True,
})
vendor = branch_env["res.partner"].create({"name": "Mobile 2000 Distributor", "supplier_rank": 1})

# 1. Purchase Order & Goods Receipt (10 units @ 50.00 = 500.00)
po = branch_env["purchase.order"].create({
    "partner_id": vendor.id,
    "company_id": branch.id,
    "picking_type_id": warehouse.in_type_id.id,
    "order_line": [(0, 0, {"product_id": product.id, "product_qty": 10.0, "price_unit": 50.0})],
})
po.button_confirm()
receipt = po.picking_ids[0]
receipt.move_ids.write({"quantity": 10.0})
receipt.button_validate()
print(f"[1] Receipt Validated: {receipt.name} | BR01/Stock: {product.with_context(warehouse=warehouse.id).qty_available} units")

# 2. Vendor Bill (500.00 on BILL journal)
bill = branch_env["account.move"].create({
    "move_type": "in_invoice",
    "partner_id": vendor.id,
    "company_id": branch.id,
    "journal_id": journal_purchase.id,
    "invoice_line_ids": [(0, 0, {
        "product_id": product.id,
        "quantity": 10.0,
        "price_unit": 50.0,
        "purchase_line_id": po.order_line[0].id,
    })],
})
bill.action_post()
print(f"[2] Vendor Bill Posted: {bill.name} ({journal_purchase.code})")

# 3. POS Session Open & 3 Orders (5 units sold @ 100.00 = 500.00 -> Cash 200.00 + Card 300.00)
session = branch_env["pos.session"].create({"config_id": pos_config.id, "user_id": cashier.id})
session.action_pos_session_open()

def _create_pos_order(qty, payment_method, amount):
    order = branch_env["pos.order"].create({
        "session_id": session.id,
        "company_id": branch.id,
        "lines": [(0, 0, {
            "product_id": product.id,
            "qty": qty,
            "price_unit": 100.0,
            "tax_ids": [(5, 0, 0)],
            "price_subtotal": amount,
            "price_subtotal_incl": amount,
        })],
        "amount_tax": 0.0,
        "amount_total": amount,
        "amount_paid": amount,
        "amount_return": 0.0,
        "payment_ids": [
            (0, 0, {"payment_method_id": payment_method.id, "amount": amount}),
        ],
    })
    order.action_pos_order_paid()
    return order

order_1 = _create_pos_order(2.0, pm_cash, 200.0)   # Retail Store BR01 - 000001 (Cash 200.00)
order_2 = _create_pos_order(2.0, pm_card, 200.0)   # Retail Store BR01 - 000002 (Card 200.00)
order_3 = _create_pos_order(1.0, pm_card, 100.0)   # Retail Store BR01 - 000003 (Card 100.00)

print(
    f"[3] POS Orders Paid: {order_1.name}, {order_2.name}, {order_3.name} | "
    f"Remaining BR01/Stock: {product.with_context(warehouse=warehouse.id).qty_available} units"
)

# 4. Close POS Session (Posts POSC, CSH1, PBNK1 + COGS 250.00)
session.action_pos_session_closing_control()
print(f"[4] POS Session Closed: {session.name}")

# 5. Output All Posted Journal Entries for Mobile 2000 - Retail Branch 01
print("\n=== Mobile 2000 - Retail Branch 01 Journal Entries ===")
for move in branch_env["account.move"].search([("company_id", "=", branch.id), ("state", "=", "posted")]):
    print(f"\n{move.name} ({move.journal_id.code} - {move.journal_id.name})")
    for line in move.line_ids:
        print(f"  {line.account_id.code} {line.account_id.name:<35} | Dr: {line.debit:>7.2f} | Cr: {line.credit:>7.2f}")

env.cr.commit()
