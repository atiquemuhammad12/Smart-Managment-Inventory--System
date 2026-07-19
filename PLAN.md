# SISMS — Build Plan

Smart Inventory, Sales and Management System (SISMS) for Sungai Tech Mini Market.
Console-based Python application. This plan tracks the remaining build work and
records the design decisions behind it (also serves as interim documentation for
the progress rubric).

## Architecture (already in place)

```
main.py                        menu loop + input helpers
app/
  constants/constants.py       paths, headers, categories, thresholds
  exceptions/inventory.py      custom exception hierarchy
  models/
    category.py                ProductCategory (StrEnum)
    product.py                 Product entity + CSV (de)serialization
    transaction.py             (TODO) Sales transaction entity
  repositories/
    base_repository.py         abstract CRUD contract
    product_repository.py      Product CSV persistence
    sales_repository.py        (TODO) Transaction CSV persistence
  services/
    inventory_service.py       inventory business logic
    sales_service.py           (TODO) sale recording + stock update
    report_service.py          (TODO) report building + file export
  utils/                       validators, id_generator, csv_manager
data/
  products.csv                 product records (>= 50)
  transactions.csv             sales history
```

## Status legend
- [x] done   - [~] in progress   - [ ] not started

---

## Done (unblock phase)
- [x] Fix `Product.from_dict` / `to_dict` (bridges `price` <-> `unit_price` column)
- [x] Rename `inventory_sevice.py` -> `inventory_service.py`
- [x] Working `main.py` menu loop: add / display / update / delete / search / low-stock
- [x] Verified CSV round-trip (write + reload)

---

## Locked design decisions

### Alert thresholds (Part D, feature 7)
The brief is the grading rubric, so the **alert status** matches its wording
exactly. Interpretations are stated here because the brief's near-expiry wording
is ambiguous.

| Status       | Rule                                             |
|--------------|--------------------------------------------------|
| EXPIRED      | `expiry_date <= today`                           |
| NEAR EXPIRY  | `today < expiry_date <= today + 14 days`         |
| LOW STOCK    | `quantity <= 5`                                  |
| NORMAL       | none of the above                                |

- **Precedence** (a product can match several): `EXPIRED > NEAR EXPIRY > LOW STOCK > NORMAL`.
- Products with **no expiry date** (e.g. accessories) can only be LOW STOCK or NORMAL.
- Constants: `LOW_STOCK_THRESHOLD = 5`, `NEAR_EXPIRY_DAYS = 14`.
- `reorder_level` stays in the model as a per-product concept; cite it in Part E
  as an improvement over the fixed threshold.

### Report file naming (Part D, evidence requirement)
- `<StudentName>_Inventory_Report (DD.MM.YYYY).txt`
- `<StudentName>_Sales History (DD.MM.YYYY).csv`

---

## Remaining work (ordered)

### 1. Sample data — 50+ product records
- [x] Fill `data/products.csv` with 52 realistic records across all 4 categories.
- [x] Spread includes low-stock, expired, near-expiry, no-expiry and normal rows
      so every alert branch is testable.

### 2. Alerts
- [x] Add `LOW_STOCK_THRESHOLD`, `NEAR_EXPIRY_DAYS` to constants.
- [x] Change `Product.is_expired` from `<` to `<=`.
- [x] Add `Product.status` property (table above, with precedence).
- [x] `InventoryService.products_with_alerts()` groups products by status.
- [x] Menu option: "Show alerts".

### 3. Sales / Transactions
- [x] `Transaction` model: transaction_id, product_id, product_name, quantity,
      date, total_amount (+ `to_dict`/`from_dict`).
- [x] `SalesRepository` (CSV, `data/transactions.csv`); tolerant of empty file.
- [x] `SalesService.record_sale()`: validate qty, call `product.sell()`,
      persist updated product AND append the transaction.
- [x] `generate_transaction_id` helper (T000001, T000002, ...).
- [x] Menu options: "Record sale", "View sales history".

### 4. Reports + file export
- [ ] `report_service`: Inventory Report, Sales Report, Alert Report.
- [ ] Print to console AND export using the filename template above.
- [ ] Menu option: "Reports".

### 5. Bonus (optional, +10)
- [ ] Monthly sales totals from transaction history.
- [ ] 3-month forecast (average-based or growth-trend projection).
- [ ] Revenue projection = forecast qty x selling price.
- [ ] Stock-sufficiency check for next 3 months + restock recommendation.
- [ ] Export results to TXT/CSV.

---

## Cross-cutting (for marks)
- [ ] README.md: overview, how to run, features, file formats.
- [ ] Keep commits small and meaningful (rubric wants >= 10 continuous commits).
- [ ] Testing evidence: screenshots + saved report files.
