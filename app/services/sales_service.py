"""
Sales business logic.

Recording a sale does three things together:
  1. reduces the product's stock (Product.sell validates the quantity),
  2. persists the updated product, and
  3. appends a Transaction row to the sales history.

The service depends on the product repository (to load/update stock) and the
sales repository (to store history), so both stay in sync after every sale.
"""

from datetime import date

from app.exceptions.inventory import ProductNotFoundError
from app.models.transaction import Transaction
from app.utils.id_generator import generate_transaction_id


class SalesService:

    def __init__(self, product_repository, sales_repository):
        self.product_repository = product_repository
        self.sales_repository = sales_repository

    def record_sale(self, product_id: str, quantity: int) -> Transaction:
        """
        Sell `quantity` units of `product_id`.

        Raises ProductNotFoundError if the product does not exist, and
        (via Product.sell) InvalidProductError / InsufficientStockError for a
        bad quantity. On success the stock is reduced, saved, and a transaction
        is recorded and returned.
        """

        product = self.product_repository.get_by_id(product_id)
        if product is None:
            raise ProductNotFoundError(f"Product '{product_id}' not found.")

        # Validates quantity and reduces stock (raises on invalid/insufficient).
        product.sell(quantity)

        # Persist the reduced stock first so history never references a sale
        # that was not applied to inventory.
        self.product_repository.update(product)

        transaction = Transaction(
            transaction_id=self._next_transaction_id(),
            product_id=product.product_id,
            product_name=product.name,
            quantity=quantity,
            date=date.today(),
            total_amount=product.price * quantity,
        )
        self.sales_repository.add(transaction)

        return transaction

    def get_sales_history(self):
        return self.sales_repository.get_all()

    def _next_transaction_id(self) -> str:
        existing_ids = [t.transaction_id for t in self.sales_repository.get_all()]
        return generate_transaction_id(existing_ids)
