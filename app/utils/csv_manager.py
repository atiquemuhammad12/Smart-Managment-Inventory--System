"""
CSV file helper functions.
"""

import csv
from pathlib import Path


class CSVManager:
    """Utility class for CSV operations."""

    @staticmethod
    def ensure_file_exists(file_path: Path, headers: list[str]) -> None:
        file_path.parent.mkdir(parents=True, exist_ok=True)

        if not file_path.exists():
            with file_path.open("w", newline="", encoding="utf-8") as file:
                writer = csv.DictWriter(file, fieldnames=headers)
                writer.writeheader()

    @staticmethod
    def read(file_path: Path) -> list[dict]:
        with file_path.open("r", newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)
            return list(reader)

    @staticmethod
    def write(
        file_path: Path,
        headers: list[str],
        rows: list[dict],
    ) -> None:
        with file_path.open("w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=headers)
            writer.writeheader()
            writer.writerows(rows)