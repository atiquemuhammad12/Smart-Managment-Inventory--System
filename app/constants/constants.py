"""
Application-wide constants.
"""

from pathlib import Path

# ==========================
# Project Paths
# ==========================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_DIR = PROJECT_ROOT / "data"

PRODUCTS_FILE = DATA_DIR / "products.csv"

# ==========================
# CSV Configuration
# ==========================

PRODUCT_HEADERS = [
    "product_id",
    "name",
    "category",
    "quantity",
    "unit_price",
    "reorder_level",
    "expiry_date",
]

DATE_FORMAT = "%Y-%m-%d"

PRODUCT_ID_PREFIX = "P"
PRODUCT_ID_LENGTH = 6

# ==========================
# Product Categories
# ==========================

PRODUCT_CATEGORIES = (
    "Computer Accessories",
    "Stationery",
    "Mobile Accessories",
    "Electronics",
)