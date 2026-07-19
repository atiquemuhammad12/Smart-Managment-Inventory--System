"""
Custom exceptions for the Smart Inventory System.
"""


class InventoryError(Exception):
    """Base class for inventory-related exceptions."""


class DuplicateProductError(InventoryError):
    """Raised when a product ID already exists."""


class ProductNotFoundError(InventoryError):
    """Raised when a product cannot be found."""


class InvalidProductError(InventoryError):
    """Raised when product data is invalid."""


class InsufficientStockError(InventoryError):
    """Raised when attempting to sell more than available stock."""