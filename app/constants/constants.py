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

TRANSACTIONS_FILE = DATA_DIR / "transactions.csv"

# Generated report files are written here.
REPORTS_DIR = PROJECT_ROOT / "reports"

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

# Used in exported report file names, e.g. "(19.07.2026)".
FILENAME_DATE_FORMAT = "%d.%m.%Y"

# Appears in report file names per the brief's template. Change to your name.
STUDENT_NAME = "Muhammad Atique"

PRODUCT_ID_PREFIX = "P"
PRODUCT_ID_LENGTH = 6

TRANSACTION_ID_PREFIX = "T"
TRANSACTION_ID_LENGTH = 6

TRANSACTION_HEADERS = [
    "transaction_id",
    "product_id",
    "product_name",
    "quantity",
    "date",
    "total_amount",
]

# ==========================
# Alert Thresholds
# ==========================

# A product is flagged LOW STOCK when its quantity is at or below this level.
LOW_STOCK_THRESHOLD = 5

# A product is flagged NEAR EXPIRY when it expires within this many days.
NEAR_EXPIRY_DAYS = 14

# ==========================
# Forecasting (Bonus)
# ==========================

# Number of months to project sales forward.
FORECAST_MONTHS = 3

# ==========================
# Product Categories
# ==========================

PRODUCT_CATEGORIES = (
    "Computer Accessories",
    "Stationery",
    "Mobile Accessories",
    "Electronics",
)