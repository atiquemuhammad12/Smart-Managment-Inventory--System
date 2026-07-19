"""
Smart Inventory, Sales and Management System (SISMS)
Console entry point + menu loop.

For now this covers the Inventory Management module (add / display / update /
delete / search / low-stock). Sales, reports and alerts will be added as
separate menu options as the project grows.
"""

from decimal import Decimal, InvalidOperation

from app.constants.constants import (
    PRODUCT_CATEGORIES,
    PRODUCTS_FILE,
    TRANSACTIONS_FILE,
)
from app.exceptions.inventory import InventoryError
from app.models.category import ProductCategory
from app.models.product import Product
from app.repositories.product_repository import ProductRepository
from app.repositories.sales_repository import SalesRepository
from app.services.forecast_service import ForecastService
from app.services.inventory_service import InventoryService
from app.services.report_service import ReportService
from app.services.sales_service import SalesService
from app.utils.id_generator import generate_product_id


# ----------------------------------------------------------------------
# Input helpers (validation loops kept in one place)
# ----------------------------------------------------------------------

def read_text(prompt, allow_blank=False):
    while True:
        value = input(f"{prompt}: ").strip()
        if value or allow_blank:
            return value
        print("This field cannot be empty.")


def read_int(prompt, minimum=0):
    while True:
        raw = input(f"{prompt}: ").strip()
        try:
            value = int(raw)
        except ValueError:
            print("Please enter a whole number.")
            continue
        if value < minimum:
            print(f"Please enter a number >= {minimum}.")
            continue
        return value


def read_decimal(prompt, minimum=Decimal("0")):
    while True:
        raw = input(f"{prompt}: ").strip()
        try:
            value = Decimal(raw)
        except (InvalidOperation, ValueError):
            print("Please enter a valid amount (e.g. 12.50).")
            continue
        if value < minimum:
            print(f"Please enter an amount >= {minimum}.")
            continue
        return value


def choose_category():
    print("\nCategories:")
    for index, name in enumerate(PRODUCT_CATEGORIES, start=1):
        print(f"  {index}. {name}")
    choice = read_int("Choose a category number", minimum=1)
    while choice > len(PRODUCT_CATEGORIES):
        print(f"Please choose between 1 and {len(PRODUCT_CATEGORIES)}.")
        choice = read_int("Choose a category number", minimum=1)
    return ProductCategory(PRODUCT_CATEGORIES[choice - 1])


# ----------------------------------------------------------------------
# Menu actions
# ----------------------------------------------------------------------

def add_product(service):
    print("\n--- Add Product ---")
    name = read_text("Product name")
    category = choose_category()
    quantity = read_int("Quantity in stock", minimum=0)
    price = read_decimal("Selling price", minimum=Decimal("0"))
    reorder_level = read_int("Reorder level", minimum=0)

    existing_ids = [p.product_id for p in service.get_all_products()]
    product_id = generate_product_id(existing_ids)

    product = Product(
        product_id=product_id,
        name=name,
        category=category,
        quantity=quantity,
        price=price,
        reorder_level=reorder_level,
    )
    service.add_product(product)
    print(f"\nAdded product {product_id} - {name}.")


def display_products(service):
    print("\n--- All Products ---")
    products = service.get_all_products()
    if not products:
        print("No products in inventory yet.")
        return

    header = f"{'ID':<8} {'Name':<25} {'Category':<22} {'Qty':>5} {'Price':>10}"
    print(header)
    print("-" * len(header))
    for p in products:
        print(
            f"{p.product_id:<8} {p.name:<25} {str(p.category):<22} "
            f"{p.quantity:>5} {p.price:>10}"
        )


def update_product(service):
    print("\n--- Update Product ---")
    product_id = read_text("Enter product ID to update")
    product = service.get_product(product_id)
    if product is None:
        print("Product not found.")
        return

    print("Leave blank to keep the current value.")
    new_name = read_text(f"Name [{product.name}]", allow_blank=True)
    if new_name:
        product.rename(new_name)

    new_qty = read_text(f"Quantity [{product.quantity}]", allow_blank=True)
    if new_qty:
        product.quantity = int(new_qty)

    new_price = read_text(f"Price [{product.price}]", allow_blank=True)
    if new_price:
        product.change_price(Decimal(new_price))

    service.update_product(product)
    print("Product updated.")


def delete_product(service):
    print("\n--- Delete Product ---")
    product_id = read_text("Enter product ID to delete")
    if service.get_product(product_id) is None:
        print("Product not found.")
        return
    service.delete_product(product_id)
    print("Product deleted.")


def search_products(service):
    print("\n--- Search Products ---")
    keyword = read_text("Enter search keyword")
    results = service.search(keyword)
    if not results:
        print("No matching products.")
        return
    for p in results:
        print(f"{p.product_id}  {p.name}  ({p.category})  qty={p.quantity}")


def show_low_stock(service):
    print("\n--- Low Stock Products ---")
    products = service.low_stock_products()
    if not products:
        print("No products are low on stock.")
        return
    for p in products:
        print(f"{p.product_id}  {p.name}  qty={p.quantity} (reorder at {p.reorder_level})")


def show_alerts(service):
    print("\n--- Product Alerts ---")
    groups = service.products_with_alerts()

    if not any(groups.values()):
        print("No alerts. All products are NORMAL.")
        return

    for status, products in groups.items():
        if not products:
            continue
        print(f"\n[{status}]")
        for p in products:
            expiry = p.expiry_date.isoformat() if p.expiry_date else "-"
            print(f"  {p.product_id}  {p.name:<25} qty={p.quantity:>4}  expiry={expiry}")


def record_sale(inventory_service, sales_service):
    print("\n--- Record Sale ---")
    product_id = read_text("Enter product ID to sell")
    product = inventory_service.get_product(product_id)
    if product is None:
        print("Product not found.")
        return

    print(f"{product.name} - in stock: {product.quantity}, price: {product.price}")
    quantity = read_int("Quantity to sell", minimum=1)

    transaction = sales_service.record_sale(product_id, quantity)
    print(
        f"\nSale recorded: {transaction.transaction_id}  "
        f"{quantity} x {product.name} = {transaction.total_amount}"
    )
    print(f"Remaining stock: {product.quantity - quantity}")


def view_sales_history(sales_service):
    print("\n--- Sales History ---")
    transactions = sales_service.get_sales_history()
    if not transactions:
        print("No sales recorded yet.")
        return

    header = (
        f"{'Txn ID':<8} {'Product':<25} {'Qty':>5} "
        f"{'Date':<12} {'Total':>10}"
    )
    print(header)
    print("-" * len(header))
    for t in transactions:
        print(
            f"{t.transaction_id:<8} {t.product_name:<25} {t.quantity:>5} "
            f"{t.date.isoformat():<12} {t.total_amount:>10}"
        )


REPORT_MENU = [
    "Inventory report",
    "Sales report",
    "Alert report",
    "Export report files (TXT + CSV)",
    "Back to main menu",
]


def reports_menu(report_service):
    while True:
        print("\n----- Reports -----")
        for index, label in enumerate(REPORT_MENU, start=1):
            print(f"  {index}. {label}")

        raw = input("\nSelect a report: ").strip()
        if not (raw.isdigit() and 1 <= int(raw) <= len(REPORT_MENU)):
            print(f"Please enter a number between 1 and {len(REPORT_MENU)}.")
            continue
        choice = int(raw)

        if choice == 1:
            print("\n" + report_service.inventory_report_text())
        elif choice == 2:
            print("\n" + report_service.sales_report_text())
        elif choice == 3:
            print("\n" + report_service.alert_report_text())
        elif choice == 4:
            txt_path = report_service.export_inventory_report()
            csv_path = report_service.export_sales_history()
            print("\nExported:")
            print(f"  {txt_path}")
            print(f"  {csv_path}")
        elif choice == 5:
            return

        input("\nPress Enter to continue...")


def sales_forecast(forecast_service):
    print("\n--- Sales Forecast (Bonus) ---")
    print(forecast_service.forecast_report_text())

    answer = input("\nExport this forecast to a file? (y/n): ").strip().lower()
    if answer == "y":
        path = forecast_service.export_forecast_report()
        print(f"Exported: {path}")


# ----------------------------------------------------------------------
# Menu loop
# ----------------------------------------------------------------------

MENU = [
    "Add product",
    "Display all products",
    "Update product",
    "Delete product",
    "Search products",
    "Show low stock",
    "Show alerts",
    "Record sale",
    "View sales history",
    "Reports",
    "Sales forecast (bonus)",
    "Exit",
]


def main():
    repository = ProductRepository(PRODUCTS_FILE)
    service = InventoryService(repository)

    sales_repository = SalesRepository(TRANSACTIONS_FILE)
    sales_service = SalesService(repository, sales_repository)

    report_service = ReportService(service, sales_service)
    forecast_service = ForecastService(service, sales_service)

    while True:
        print("\n===== Smart Inventory System =====")
        for index, label in enumerate(MENU, start=1):
            print(f"  {index}. {label}")

        raw = input("\nSelect an option: ").strip()
        if not (raw.isdigit() and 1 <= int(raw) <= len(MENU)):
            print(f"Please enter a number between 1 and {len(MENU)}.")
            continue
        choice = int(raw)

        try:
            if choice == 1:
                add_product(service)
            elif choice == 2:
                display_products(service)
            elif choice == 3:
                update_product(service)
            elif choice == 4:
                delete_product(service)
            elif choice == 5:
                search_products(service)
            elif choice == 6:
                show_low_stock(service)
            elif choice == 7:
                show_alerts(service)
            elif choice == 8:
                record_sale(service, sales_service)
            elif choice == 9:
                view_sales_history(sales_service)
            elif choice == 10:
                reports_menu(report_service)
            elif choice == 11:
                sales_forecast(forecast_service)
            elif choice == 12:
                print("\nGoodbye!")
                break
        except InventoryError as error:
            print(f"\nError: {error}")

        input("\nPress Enter to continue...")


if __name__ == "__main__":
    main()
