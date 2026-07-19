import csv
from pathlib import Path

from app.constants.constants import TRANSACTION_HEADERS
from app.models.transaction import Transaction


class SalesRepository:
    """CSV-backed store for sales transactions (append-only history)."""

    FIELDNAMES = TRANSACTION_HEADERS

    def __init__(self, csv_path: str):
        self.csv_path = Path(csv_path)
        self._ensure_header()

    def _ensure_header(self) -> None:
        """Create the file with a header row if it is missing or empty."""

        needs_header = (
            not self.csv_path.exists()
            or self.csv_path.stat().st_size == 0
        )

        if needs_header:
            with open(self.csv_path, "w", newline="") as file:
                writer = csv.DictWriter(file, fieldnames=self.FIELDNAMES)
                writer.writeheader()

    def get_all(self):
        with open(self.csv_path, newline="") as file:
            reader = csv.DictReader(file)
            return [Transaction.from_dict(row) for row in reader]

    def add(self, transaction: Transaction):
        """Append one transaction to the history file."""

        with open(self.csv_path, "a", newline="") as file:
            writer = csv.DictWriter(file, fieldnames=self.FIELDNAMES)
            writer.writerow(transaction.to_dict())
