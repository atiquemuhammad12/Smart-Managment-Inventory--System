"""
Utility functions for generating IDs.
"""

from app.constants.constants import (
    PRODUCT_ID_LENGTH,
    PRODUCT_ID_PREFIX,
    TRANSACTION_ID_LENGTH,
    TRANSACTION_ID_PREFIX,
)


def _next_sequential_id(existing_ids: list[str], prefix: str, length: int) -> str:
    """Return the next zero-padded ID after the highest existing one."""

    if not existing_ids:
        next_number = 1
    else:
        numbers = [
            int(existing_id.replace(prefix, ""))
            for existing_id in existing_ids
        ]
        next_number = max(numbers) + 1

    return f"{prefix}{next_number:0{length}d}"


def generate_product_id(existing_ids: list[str]) -> str:
    """
    Generate the next sequential product ID.

    Example:
        P000001
        P000002
    """

    return _next_sequential_id(existing_ids, PRODUCT_ID_PREFIX, PRODUCT_ID_LENGTH)


def generate_transaction_id(existing_ids: list[str]) -> str:
    """
    Generate the next sequential transaction ID.

    Example:
        T000001
        T000002
    """

    return _next_sequential_id(
        existing_ids, TRANSACTION_ID_PREFIX, TRANSACTION_ID_LENGTH
    )