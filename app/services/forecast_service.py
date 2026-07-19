"""
Sales forecasting (bonus feature).

Method: average-based projection.
  1. Group past sales by calendar month to get monthly totals.
  2. For each product, average monthly quantity = units sold / number of
     months that have any sales in the history.
  3. Project the next FORECAST_MONTHS by multiplying that average.
  4. Estimate revenue = projected quantity x current selling price.
  5. Compare projected demand against current stock to flag shortages and
     recommend a restock quantity.

Only products that have at least one recorded sale can be forecast, because the
projection is derived from actual sales history.
"""

from collections import defaultdict
from datetime import date
from decimal import Decimal

from app.constants.constants import (
    FORECAST_MONTHS,
    FILENAME_DATE_FORMAT,
    REPORTS_DIR,
    STUDENT_NAME,
)


class ForecastService:

    def __init__(self, inventory_service, sales_service):
        self.inventory_service = inventory_service
        self.sales_service = sales_service

    # ------------------------------------------------------------------
    # Calculations
    # ------------------------------------------------------------------

    def monthly_sales(self) -> dict:
        """
        Total units and revenue per calendar month.

        Returns {"YYYY-MM": {"units": int, "revenue": Decimal}} sorted by month.
        """

        buckets: dict = {}

        for t in self.sales_service.get_sales_history():
            month = t.date.strftime("%Y-%m")
            if month not in buckets:
                buckets[month] = {"units": 0, "revenue": Decimal("0")}
            buckets[month]["units"] += t.quantity
            buckets[month]["revenue"] += t.total_amount

        return dict(sorted(buckets.items()))

    def _months_in_history(self) -> int:
        """Number of distinct months that contain at least one sale (min 1)."""

        months = {
            t.date.strftime("%Y-%m")
            for t in self.sales_service.get_sales_history()
        }
        return max(len(months), 1)

    def product_forecasts(self) -> list:
        """
        Per-product forecast rows for the next FORECAST_MONTHS.

        Each row: product_id, name, avg_monthly, forecast_qty, projected_revenue,
        current_stock, is_sufficient, restock_qty.
        """

        history = self.sales_service.get_sales_history()
        if not history:
            return []

        months = self._months_in_history()

        units_sold = defaultdict(int)
        for t in history:
            units_sold[t.product_id] += t.quantity

        products = {
            p.product_id: p
            for p in self.inventory_service.get_all_products()
        }

        rows = []
        for product_id, total_units in units_sold.items():
            product = products.get(product_id)
            if product is None:
                # Product was sold in the past but has since been deleted.
                continue

            avg_monthly = total_units / months
            forecast_qty = round(avg_monthly * FORECAST_MONTHS)
            projected_revenue = product.price * forecast_qty
            is_sufficient = product.quantity >= forecast_qty
            restock_qty = max(0, forecast_qty - product.quantity)

            rows.append(
                {
                    "product_id": product_id,
                    "name": product.name,
                    "avg_monthly": avg_monthly,
                    "forecast_qty": forecast_qty,
                    "projected_revenue": projected_revenue,
                    "current_stock": product.quantity,
                    "is_sufficient": is_sufficient,
                    "restock_qty": restock_qty,
                }
            )

        rows.sort(key=lambda row: row["product_id"])
        return rows

    def restock_recommendations(self) -> list:
        """Forecast rows where current stock will not cover projected demand."""

        return [row for row in self.product_forecasts() if row["restock_qty"] > 0]

    # ------------------------------------------------------------------
    # Text report + export
    # ------------------------------------------------------------------

    def forecast_report_text(self) -> str:
        lines = []
        line = "=" * 70
        generated = date.today().strftime("%Y-%m-%d")
        lines.append(line)
        lines.append(f"   SMART INVENTORY SYSTEM - SALES FORECAST ({FORECAST_MONTHS} MONTHS)")
        lines.append(f"   Method: average-based projection    Generated: {generated}")
        lines.append(line)

        monthly = self.monthly_sales()
        if not monthly:
            lines.append("")
            lines.append("No sales history yet - record some sales to enable forecasting.")
            return "\n".join(lines)

        lines.append("")
        lines.append("MONTHLY SALES (history)")
        lines.append(f"  {'Month':<10} {'Units':>8} {'Revenue':>12}")
        lines.append("  " + "-" * 32)
        for month, data in monthly.items():
            lines.append(
                f"  {month:<10} {data['units']:>8} {data['revenue']:>12.2f}"
            )

        forecasts = self.product_forecasts()
        lines.append("")
        lines.append(f"PER-PRODUCT FORECAST (next {FORECAST_MONTHS} months)")
        header = (
            f"  {'ID':<8} {'Name':<22} {'Avg/Mo':>8} {'Forecast':>9} "
            f"{'ProjRev':>10} {'Stock':>6} {'Enough?':>8} {'Restock':>8}"
        )
        lines.append(header)
        lines.append("  " + "-" * (len(header) - 2))
        for row in forecasts:
            lines.append(
                f"  {row['product_id']:<8} {row['name'][:22]:<22} "
                f"{row['avg_monthly']:>8.1f} {row['forecast_qty']:>9} "
                f"{row['projected_revenue']:>10.2f} {row['current_stock']:>6} "
                f"{('YES' if row['is_sufficient'] else 'NO'):>8} "
                f"{row['restock_qty']:>8}"
            )

        recommendations = self.restock_recommendations()
        lines.append("")
        lines.append("RESTOCK RECOMMENDATIONS")
        if not recommendations:
            lines.append("  Current stock is sufficient for all products.")
        else:
            for row in recommendations:
                lines.append(
                    f"  {row['product_id']}  {row['name']}: "
                    f"order {row['restock_qty']} more "
                    f"(stock {row['current_stock']} < forecast {row['forecast_qty']})"
                )

        return "\n".join(lines)

    def export_forecast_report(self) -> str:
        """Write the forecast report to a .txt file and return its path."""

        REPORTS_DIR.mkdir(parents=True, exist_ok=True)
        today = date.today().strftime(FILENAME_DATE_FORMAT)
        path = REPORTS_DIR / f"{STUDENT_NAME}_Sales_Forecast ({today}).txt"

        with open(path, "w", encoding="utf-8") as file:
            file.write(self.forecast_report_text())
            file.write("\n")

        return str(path)
