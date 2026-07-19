"""
Utility functions for generating IDs.
"""

from app.constants.constants import PRODUCT_ID_LENGTH, PRODUCT_ID_PREFIX


def generate_product_id(existing_ids: list[str]) -> str:
    """
    Generate the next sequential product ID.

    Example:
        P000001
        P000002
    """

    if not existing_ids:
        next_number = 1
    else:
        numbers = [
            int(product_id.replace(PRODUCT_ID_PREFIX, ""))
            for product_id in existing_ids
        ]
        next_number = max(numbers) + 1

    return (
        f"{PRODUCT_ID_PREFIX}"
        f"{next_number:0{PRODUCT_ID_LENGTH}d}"
    )