from utils.validators import validate_non_empty, validate_positive_number, validate_positive_integer


class Product:
    def __init__(self, product_id, name, category, price, stock_quantity):
        self.product_id = validate_non_empty(product_id, "Product ID")
        self.name = validate_non_empty(name, "Product name")
        self.category = validate_non_empty(category, "Category")
        self.price = validate_positive_number(price, "Price")
        if int(stock_quantity) < 0:
            raise ValueError("Stock cannot be negative.")
        self.stock_quantity = validate_positive_integer(stock_quantity, "Stock quantity") if int(stock_quantity) > 0 else 0

    def display_product(self):
        print(f"{self.product_id} | {self.name} | {self.category} | Rs. {self.price:.2f} | Stock: {self.stock_quantity}")

    def update_price(self, price):
        self.price = validate_positive_number(price, "Price")

    def update_stock(self, stock_quantity):
        try:
            quantity = int(stock_quantity)
        except (TypeError, ValueError) as exc:
            raise ValueError("Stock quantity must be a whole number.") from exc
        if quantity < 0:
            raise ValueError("Stock cannot be negative.")
        self.stock_quantity = quantity

    def check_availability(self, quantity=1):
        try:
            quantity = int(quantity)
        except (TypeError, ValueError):
            return False
        return quantity > 0 and quantity <= self.stock_quantity

    def to_dict(self):
        return {"product_id": self.product_id, "name": self.name, "category": self.category,
                "price": self.price, "stock_quantity": self.stock_quantity}

    @classmethod
    def from_dict(cls, data):
        return cls(data["product_id"], data["name"], data["category"], data["price"], data["stock_quantity"])

