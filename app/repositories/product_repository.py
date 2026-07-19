import csv
from pathlib import Path

from app.models.product import Product
from app.repositories.base_repository import BaseRepository


class ProductRepository(BaseRepository):

    FIELDNAMES = [
        "product_id",
        "name",
        "category",
        "quantity",
        "unit_price",
        "reorder_level",
        "expiry_date",
    ]

    def __init__(self, csv_path: str):
        self.csv_path = Path(csv_path)

        if not self.csv_path.exists():
            with open(self.csv_path, "w", newline="") as file:
                writer = csv.DictWriter(file, fieldnames=self.FIELDNAMES)
                writer.writeheader()

    def get_all(self):

        with open(self.csv_path, newline="") as file:
            reader = csv.DictReader(file)
            return [Product.from_dict(row) for row in reader]

    def get_by_id(self, product_id):

        for product in self.get_all():
            if product.product_id == product_id:
                return product

        return None

    def add(self, product: Product):

        products = self.get_all()
        products.append(product)

        self._save(products)

    def update(self, updated_product: Product):

        products = self.get_all()

        for index, product in enumerate(products):
            if product.product_id == updated_product.product_id:
                products[index] = updated_product
                self._save(products)
                return

        raise ValueError("Product not found.")

    def delete(self, product_id):

        products = [
            product
            for product in self.get_all()
            if product.product_id != product_id
        ]

        self._save(products)

    def _save(self, products):

        with open(self.csv_path, "w", newline="") as file:
            writer = csv.DictWriter(file, fieldnames=self.FIELDNAMES)

            writer.writeheader()

            for product in products:
                writer.writerow(product.to_dict())