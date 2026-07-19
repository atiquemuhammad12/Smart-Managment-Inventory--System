"""
Product category definitions.
"""

from enum import StrEnum


class ProductCategory(StrEnum):
    """Supported product categories."""

    COMPUTER_ACCESSORIES = "Computer Accessories"
    MOBILE_ACCESSORIES = "Mobile Accessories"
    STATIONERY = "Stationery"
    ELECTRONICS = "Electronics"