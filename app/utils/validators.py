"""
Validation helper functions.
"""

from decimal import Decimal

from app.constants.constants import PRODUCT_CATEGORIES
from app.exceptions.inventory import InvalidProductError


def validate_non_empty(value: str, field_name: str) -> None:
    if not value.strip():
        raise InvalidProductError(f"{field_name} cannot be empty.")


def validate_positive_int(value: int, field_name: str) -> None:
    if value < 0:
        raise InvalidProductError(f"{field_name} cannot be negative.")


def validate_price(price: Decimal) -> None:
    if price < Decimal("0.00"):
        raise InvalidProductError("Unit price cannot be negative.")


def validate_category(category: str) -> None:
    if category not in PRODUCT_CATEGORIES:
        raise InvalidProductError(
            f"Invalid category. Choose from: {', '.join(PRODUCT_CATEGORIES)}"
        )