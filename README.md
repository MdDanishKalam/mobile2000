# Mobile 2000 - Retail Branch & POS Setup (Odoo 20)

This module sets up **Mobile 2000 - Retail Branch 01** as a sub-company branch under **Mobile 2000** in Odoo 20, connecting **Inventory**, **Point of Sale**, **Purchase**, and **Accounting**.

## Setup Notes
- **Branch vs. Separate Company:** Keeps Mobile 2000's Chart of Accounts, currency, and taxes shared while isolating store warehouses (`BR01`), POS (`Retail Store BR01`), journals, and user logins. Finance can view branch P&L or combined company reports without manual eliminations.
- **Valuation & Accounting:** Uses `AVCO` (`average`) costing with `real_time` inventory valuation so stock updates on receipt/POS validation and COGS posts when the POS session closes.

## Installation
1. Put `mobile2000_retail_branch` in your Odoo 20 `addons` folder.
2. Update the Apps List and install `mobile2000_retail_branch`.
3. Run the sample transaction script via Odoo shell:
   ```bash
   odoo-bin shell -d <your_database> --no-http < mobile2000_retail_branch/scripts/demo_transaction_flow.py
   ```

## Included Records
- **Branch:** `Mobile 2000 - Retail Branch 01` (under `Mobile 2000`)
- **Warehouse:** `Mobile 2000 - BR01 Warehouse` (`BR01`)
- **Journals:** `POSC` (`Point of Sale Closing`), `CSH1` (`Cash`), `PBNK1` (`Bank`), `BILL` (`Vendor Bills`)
- **POS Shop:** `Retail Store BR01` (`Cash` + `Card`)
- **Users:** `BR01 Store Cashier` and `BR01 Store Manager` (limited to `Mobile 2000 - Retail Branch 01`)
