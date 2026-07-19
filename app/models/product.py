"""
Product domain entity.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, timedelta
from decimal import Decimal

from app.constants.constants import (
    DATE_FORMAT,
    LOW_STOCK_THRESHOLD,
    NEAR_EXPIRY_DAYS,
)
from app.exceptions.inventory import (
    InsufficientStockError,
    InvalidProductError,
)
from app.models.category import ProductCategory


@dataclass(slots=True)
class Product:
    """
    Represents an inventory item.
    """

    product_id: str
    name: str
    category: ProductCategory
    quantity: int
    price: Decimal
    reorder_level: int
    expiry_date: date | None = None

    def __post_init__(self) -> None:
        self.name = self.name.strip()

        if not self.product_id.strip():
            raise InvalidProductError("Product ID cannot be empty.")

        if not self.name:
            raise InvalidProductError("Product name cannot be empty.")

        if self.quantity < 0:
            raise InvalidProductError("Quantity cannot be negative.")

        if self.reorder_level < 0:
            raise InvalidProductError(
                "Reorder level cannot be negative."
            )

        if self.price < Decimal("0"):
            raise InvalidProductError(
                "Price cannot be negative."
            )

    @property
    def is_low_stock(self) -> bool:
        """True when stock is at or below the alert threshold (brief: qty <= 5)."""
        return self.quantity <= LOW_STOCK_THRESHOLD

    @property
    def has_expiry(self) -> bool:
        return self.expiry_date is not None

    @property
    def is_expired(self) -> bool:
        """True when the expiry date is today or already past (brief: <= today)."""
        if self.expiry_date is None:
            return False

        return self.expiry_date <= date.today()

    @property
    def is_near_expiry(self) -> bool:
        """True when not yet expired but expiring within NEAR_EXPIRY_DAYS."""
        if self.expiry_date is None:
            return False

        today = date.today()
        return today < self.expiry_date <= today + timedelta(days=NEAR_EXPIRY_DAYS)

    @property
    def status(self) -> str:
        """
        Alert status for reports.

        Precedence (most urgent first):
            EXPIRED > NEAR EXPIRY > LOW STOCK > NORMAL
        """
        if self.is_expired:
            return "EXPIRED"
        if self.is_near_expiry:
            return "NEAR EXPIRY"
        if self.is_low_stock:
            return "LOW STOCK"
        return "NORMAL"

    @property
    def stock_value(self) -> Decimal:
        return self.price * self.quantity

    def sell(self, quantity: int) -> None:
        if quantity <= 0:
            raise InvalidProductError(
                "Quantity must be greater than zero."
            )

        if quantity > self.quantity:
            raise InsufficientStockError(
                "Insufficient stock."
            )

        self.quantity -= quantity

    def restock(self, quantity: int) -> None:
        if quantity <= 0:
            raise InvalidProductError(
                "Quantity must be greater than zero."
            )

        self.quantity += quantity

    def rename(self, name: str) -> None:
        name = name.strip()

        if not name:
            raise InvalidProductError(
                "Product name cannot be empty."
            )

        self.name = name

    def change_price(self, price: Decimal) -> None:
        if price < Decimal("0"):
            raise InvalidProductError(
                "Price cannot be negative."
            )

        self.price = price

    def change_category(
        self,
        category: ProductCategory,
    ) -> None:
        self.category = category

    def change_reorder_level(
        self,
        reorder_level: int,
    ) -> None:
        if reorder_level < 0:
            raise InvalidProductError(
                "Reorder level cannot be negative."
            )

        self.reorder_level = reorder_level

    def change_expiry_date(
        self,
        expiry_date: date | None,
    ) -> None:
        self.expiry_date = expiry_date

    # ------------------------------------------------------------------
    # CSV serialization
    #
    # The CSV column for the selling price is "unit_price", but inside the
    # program the attribute is named "price". These two methods bridge that
    # name gap and convert types (str <-> int/Decimal/date) so the repository
    # can persist and load Product objects.
    # ------------------------------------------------------------------

    def to_dict(self) -> dict[str, str]:
        """Convert this product into a row of CSV-ready strings."""

        return {
            "product_id": self.product_id,
            "name": self.name,
            "category": str(self.category),
            "quantity": str(self.quantity),
            "unit_price": str(self.price),
            "reorder_level": str(self.reorder_level),
            "expiry_date": (
                self.expiry_date.strftime(DATE_FORMAT)
                if self.expiry_date is not None
                else ""
            ),
        }

    @classmethod
    def from_dict(cls, row: dict[str, str]) -> Product:
        """Build a Product from a CSV row (all values are strings)."""

        raw_expiry = row.get("expiry_date", "").strip()
        expiry_date = (
            datetime.strptime(raw_expiry, DATE_FORMAT).date()
            if raw_expiry
            else None
        )

        return cls(
            product_id=row["product_id"],
            name=row["name"],
            category=ProductCategory(row["category"]),
            quantity=int(row["quantity"]),
            price=Decimal(row["unit_price"]),
            reorder_level=int(row["reorder_level"]),
            expiry_date=expiry_date,
        )