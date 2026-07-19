# Smart Inventory, Sales and Management System (SISMS)

A console-based (CLI) inventory, sales and management system for **Sungai Tech
Mini Market**, written in Python. It replaces the shop's manual notebook/
spreadsheet process by managing product records, recording sales, updating stock
automatically, raising stock and expiry alerts, and generating reports.

> PRG4064 assignment project. Console application only (no GUI).

---

## Features

**Inventory management**
- Add, update, delete and display product records
- Auto-generated product IDs (`P000001`, `P000002`, ...)
- Search products by ID or name
- Input validation on every field (no empty names, no negative stock/price, etc.)

**Sales**
- Record a sale by product ID and quantity
- Stock is reduced automatically after each sale
- Sales history is stored with Transaction ID, Product, Quantity, Date and Total
- Selling more than the available stock is rejected

**Alerts** (shown per product, most urgent first)
| Status        | Rule                                       |
|---------------|--------------------------------------------|
| `EXPIRED`     | expiry date is today or earlier            |
| `NEAR EXPIRY` | expires within the next 14 days            |
| `LOW STOCK`   | quantity is 5 or fewer                     |
| `NORMAL`      | none of the above                          |

**Reports** (viewable on screen and exportable to file)
- Inventory Report — all products, stock summary, status and alerts
- Sales Report — transactions with total units and revenue
- Product Alert Report — products grouped by alert status

**Bonus — sales forecasting**
- Monthly sales totals from the sales history
- Average-based 3-month sales forecast per product
- Revenue projection (forecast quantity × selling price)
- Stock-sufficiency check for the next 3 months
- Automated restocking recommendations

---

## How to run

Requires **Python 3.12+** (uses `StrEnum`, `slots` dataclasses and modern typing).

```bash
python main.py
```

Then choose options from the menu:

```
  1. Add product          7. Show alerts
  2. Display all products  8. Record sale
  3. Update product        9. View sales history
  4. Delete product       10. Reports
  5. Search products      11. Sales forecast (bonus)
  6. Show low stock       12. Exit
```

No third-party packages are required (standard library only).

---

## Project structure

```
main.py                          Menu loop, input helpers, screen actions
app/
  constants/constants.py         File paths, CSV headers, thresholds, student name
  exceptions/inventory.py        Custom exception hierarchy
  models/
    category.py                  ProductCategory (enum of the 4 categories)
    product.py                   Product entity: validation, status, sell/restock
    transaction.py               Transaction entity (one sale)
  repositories/
    base_repository.py           Abstract CRUD contract
    product_repository.py        Product CSV persistence
    sales_repository.py          Transaction CSV persistence (append-only)
  services/
    inventory_service.py         Inventory rules (add/update/delete/search/alerts)
    sales_service.py             Records a sale: reduce stock + save history
    report_service.py            Builds and exports reports
    forecast_service.py          Bonus sales forecasting
  utils/
    id_generator.py              Sequential product/transaction IDs
    validators.py                Reusable validation helpers
    csv_manager.py               CSV read/write helpers
data/
  products.csv                   Product records (50+)
  transactions.csv               Sales history
reports/                         Generated report files (created at runtime)
```

The code is layered so each concern is separate: **models** hold data and rules,
**repositories** handle file storage, **services** hold business logic, and
**main.py** handles the console interface.

---

## Data files

Data is stored in CSV files under `data/`.

**`products.csv`**
```
product_id,name,category,quantity,unit_price,reorder_level,expiry_date
P000001,Wireless Mouse,Computer Accessories,25,45.90,5,
P000031,AA Alkaline Battery 4pk,Electronics,50,9.90,15,2026-07-10
```
`expiry_date` is optional (blank for products that do not expire) and uses the
`YYYY-MM-DD` format.

**`transactions.csv`**
```
transaction_id,product_id,product_name,quantity,date,total_amount
T000001,P000001,Wireless Mouse,3,2026-07-19,137.70
```

---

## Exported report files

Reports export to the `reports/` folder using the assignment's naming template
(the name comes from `STUDENT_NAME` in `constants.py`):

- `<StudentName>_Inventory_Report (DD.MM.YYYY).txt`
- `<StudentName>_Sales History (DD.MM.YYYY).csv`
- `<StudentName>_Sales_Forecast (DD.MM.YYYY).txt`

---

## Configuration

Edit `app/constants/constants.py` to change:

| Constant              | Purpose                                   | Default        |
|-----------------------|-------------------------------------------|----------------|
| `STUDENT_NAME`        | prefix used in exported report file names | `Muhammad Atique` |
| `LOW_STOCK_THRESHOLD` | quantity at/below which stock is "low"    | `5`            |
| `NEAR_EXPIRY_DAYS`    | days ahead counted as "near expiry"       | `14`           |
| `FORECAST_MONTHS`     | months projected by the forecast          | `3`            |
