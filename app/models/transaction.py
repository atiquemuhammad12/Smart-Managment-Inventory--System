"""
Sales transaction entity.

One Transaction records a single sale: which product, how many units, when,
and the total amount charged. Instances are persisted as rows in
data/transactions.csv (the sales history).
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal

from app.constants.constants import DATE_FORMAT


@dataclass(slots=True)
class Transaction:
    """A single completed sale."""

    transaction_id: str
    product_id: str
    product_name: str
    quantity: int
    date: date
    total_amount: Decimal

    def to_dict(self) -> dict[str, str]:
        """Convert this transaction into a row of CSV-ready strings."""

        return {
            "transaction_id": self.transaction_id,
            "product_id": self.product_id,
            "product_name": self.product_name,
            "quantity": str(self.quantity),
            "date": self.date.strftime(DATE_FORMAT),
            "total_amount": str(self.total_amount),
        }

    @classmethod
    def from_dict(cls, row: dict[str, str]) -> Transaction:
        """Build a Transaction from a CSV row (all values are strings)."""

        return cls(
            transaction_id=row["transaction_id"],
            product_id=row["product_id"],
            product_name=row["product_name"],
            quantity=int(row["quantity"]),
            date=datetime.strptime(row["date"], DATE_FORMAT).date(),
            total_amount=Decimal(row["total_amount"]),
        )
