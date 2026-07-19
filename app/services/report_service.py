"""
Report generation and file export.

Builds three human-readable reports (Inventory, Sales, Alerts) and exports two
files using the naming template required by the brief:

    <StudentName>_Inventory_Report (DD.MM.YYYY).txt
    <StudentName>_Sales History (DD.MM.YYYY).csv

The .txt inventory report contains product records, inventory summary and the
product status/alerts, so it satisfies the evidence requirement in one file.
"""

import csv
from datetime import date
from decimal import Decimal

from app.constants.constants import (
    FILENAME_DATE_FORMAT,
    REPORTS_DIR,
    STUDENT_NAME,
    TRANSACTION_HEADERS,
)


class ReportService:

    def __init__(self, inventory_service, sales_service):
        self.inventory_service = inventory_service
        self.sales_service = sales_service

    # ------------------------------------------------------------------
    # Text reports (also printed to the console)
    # ------------------------------------------------------------------

    def inventory_report_text(self) -> str:
        products = self.inventory_service.get_all_products()
        lines = []

        lines.append(self._banner("INVENTORY REPORT"))
        lines.append("")
        lines.append("PRODUCT RECORDS")

        header = (
            f"{'ID':<8} {'Name':<25} {'Category':<22} "
            f"{'Qty':>4} {'Price':>9} {'Expiry':<12} {'Status':<12}"
        )
        lines.append(header)
        lines.append("-" * len(header))

        total_units = 0
        total_value = Decimal("0")
        status_counts = {"EXPIRED": 0, "NEAR EXPIRY": 0, "LOW STOCK": 0, "NORMAL": 0}

        for p in products:
            expiry = p.expiry_date.strftime("%Y-%m-%d") if p.expiry_date else "-"
            lines.append(
                f"{p.product_id:<8} {p.name:<25} {str(p.category):<22} "
                f"{p.quantity:>4} {p.price:>9.2f} {expiry:<12} {p.status:<12}"
            )
            total_units += p.quantity
            total_value += p.stock_value
            status_counts[p.status] += 1

        lines.append("")
        lines.append("SUMMARY")
        lines.append(f"  Total products    : {len(products)}")
        lines.append(f"  Total stock units : {total_units}")
        lines.append(f"  Total stock value : RM {total_value:.2f}")
        lines.append(
            "  By status         : "
            f"EXPIRED={status_counts['EXPIRED']}, "
            f"NEAR EXPIRY={status_counts['NEAR EXPIRY']}, "
            f"LOW STOCK={status_counts['LOW STOCK']}, "
            f"NORMAL={status_counts['NORMAL']}"
        )
        lines.append("")
        lines.append(self.alert_report_text())

        return "\n".join(lines)

    def sales_report_text(self) -> str:
        transactions = self.sales_service.get_sales_history()
        lines = []

        lines.append(self._banner("SALES REPORT"))
        lines.append("")

        if not transactions:
            lines.append("No sales recorded yet.")
            return "\n".join(lines)

        header = (
            f"{'Txn ID':<8} {'Product':<25} {'Qty':>4} "
            f"{'Date':<12} {'Total':>10}"
        )
        lines.append(header)
        lines.append("-" * len(header))

        total_units = 0
        total_revenue = Decimal("0")

        for t in transactions:
            lines.append(
                f"{t.transaction_id:<8} {t.product_name:<25} {t.quantity:>4} "
                f"{t.date.strftime('%Y-%m-%d'):<12} {t.total_amount:>10.2f}"
            )
            total_units += t.quantity
            total_revenue += t.total_amount

        lines.append("")
        lines.append("SUMMARY")
        lines.append(f"  Total transactions : {len(transactions)}")
        lines.append(f"  Total units sold   : {total_units}")
        lines.append(f"  Total revenue      : RM {total_revenue:.2f}")

        return "\n".join(lines)

    def alert_report_text(self) -> str:
        groups = self.inventory_service.products_with_alerts()
        lines = ["PRODUCT ALERTS"]

        if not any(groups.values()):
            lines.append("  All products are NORMAL. No alerts.")
            return "\n".join(lines)

        for status, products in groups.items():
            if not products:
                continue
            lines.append(f"  [{status}]")
            for p in products:
                expiry = p.expiry_date.strftime("%Y-%m-%d") if p.expiry_date else "-"
                lines.append(
                    f"    {p.product_id}  {p.name:<25} "
                    f"qty={p.quantity:>4}  expiry={expiry}"
                )

        return "\n".join(lines)

    # ------------------------------------------------------------------
    # File export (brief naming template)
    # ------------------------------------------------------------------

    def export_inventory_report(self) -> str:
        """Write the inventory report to a .txt file and return its path."""

        REPORTS_DIR.mkdir(parents=True, exist_ok=True)
        today = date.today().strftime(FILENAME_DATE_FORMAT)
        path = REPORTS_DIR / f"{STUDENT_NAME}_Inventory_Report ({today}).txt"

        with open(path, "w", encoding="utf-8") as file:
            file.write(self.inventory_report_text())
            file.write("\n")

        return str(path)

    def export_sales_history(self) -> str:
        """Write the sales history to a .csv file and return its path."""

        REPORTS_DIR.mkdir(parents=True, exist_ok=True)
        today = date.today().strftime(FILENAME_DATE_FORMAT)
        path = REPORTS_DIR / f"{STUDENT_NAME}_Sales History ({today}).csv"

        transactions = self.sales_service.get_sales_history()

        with open(path, "w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=TRANSACTION_HEADERS)
            writer.writeheader()
            for transaction in transactions:
                writer.writerow(transaction.to_dict())

        return str(path)

    # ------------------------------------------------------------------

    def _banner(self, title: str) -> str:
        line = "=" * 60
        generated = date.today().strftime("%Y-%m-%d")
        return f"{line}\n   SMART INVENTORY SYSTEM - {title}\n   Generated: {generated}\n{line}"
