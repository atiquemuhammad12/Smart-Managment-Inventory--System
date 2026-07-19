from app.models.product import Product


class InventoryService:

    def __init__(self, repository):
        self.repository = repository

    def add_product(self, product: Product):

        if self.repository.get_by_id(product.product_id):
            raise ValueError("Product ID already exists.")

        self.repository.add(product)

    def update_product(self, product: Product):

        self.repository.update(product)

    def delete_product(self, product_id: str):

        self.repository.delete(product_id)

    def get_product(self, product_id: str):

        return self.repository.get_by_id(product_id)

    def get_all_products(self):

        return self.repository.get_all()

    def search(self, keyword: str):

        keyword = keyword.lower()

        return [
            product
            for product in self.repository.get_all()
            if keyword in product.product_id.lower()
            or keyword in product.name.lower()
        ]

    def low_stock_products(self):

        return [
            product
            for product in self.repository.get_all()
            if product.is_low_stock
        ]

    def expired_products(self):

        return [
            product
            for product in self.repository.get_all()
            if product.is_expired
        ]

    def products_with_alerts(self):
        """
        All non-normal products grouped by status.

        Returns a dict: {"EXPIRED": [...], "NEAR EXPIRY": [...], "LOW STOCK": [...]}.
        Products with status NORMAL are excluded.
        """

        groups = {
            "EXPIRED": [],
            "NEAR EXPIRY": [],
            "LOW STOCK": [],
        }

        for product in self.repository.get_all():
            if product.status in groups:
                groups[product.status].append(product)

        return groups