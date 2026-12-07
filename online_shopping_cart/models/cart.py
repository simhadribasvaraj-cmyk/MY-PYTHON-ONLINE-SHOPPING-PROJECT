from utils.validators import validate_positive_integer


class Cart:
    def __init__(self, customer_id, cart_items=None):
        self.customer_id = str(customer_id)
        self.cart_items = cart_items if isinstance(cart_items, list) else []

    def add_item(self, product_id, quantity, products):
        product = products.get(str(product_id))
        if product is None:
            raise ValueError("Product ID not found.")
        quantity = validate_positive_integer(quantity)
        existing = next((item for item in self.cart_items if item["product_id"] == product.product_id), None)
        final_quantity = quantity if existing is None else existing["quantity"] + quantity
        if not product.check_availability(final_quantity):
            raise ValueError("Requested quantity exceeds available stock.")
        if existing:
            existing["quantity"] = final_quantity
        else:
            self.cart_items.append({"product_id": product.product_id, "quantity": quantity})
        return True

    def remove_item(self, product_id):
        for index, item in enumerate(self.cart_items):
            if item["product_id"] == str(product_id):
                del self.cart_items[index]
                return True
        raise ValueError("Product is not in the cart.")

    def update_quantity(self, product_id, quantity, products):
        quantity = validate_positive_integer(quantity)
        product = products.get(str(product_id))
        if product is None:
            raise ValueError("Product ID not found.")
        if not product.check_availability(quantity):
            raise ValueError("Requested quantity exceeds available stock.")
        for item in self.cart_items:
            if item["product_id"] == str(product_id):
                item["quantity"] = quantity
                return True
        raise ValueError("Product is not in the cart.")

    def calculate_subtotal(self, products):
        subtotal = 0.0
        for item in self.cart_items:
            product = products.get(item["product_id"])
            if product:
                subtotal += product.price * item["quantity"]
        return round(subtotal, 2)

    def display_cart(self, products):
        if not self.cart_items:
            print("Cart is empty.")
            return
        print("Product ID | Product Name | Quantity | Unit Price | Total")
        for item in self.cart_items:
            product = products.get(item["product_id"])
            if product:
                total = product.price * item["quantity"]
                print(f"{product.product_id} | {product.name} | {item['quantity']} | Rs. {product.price:.2f} | Rs. {total:.2f}")

    def clear_cart(self):
        self.cart_items = []

    def to_dict(self):
        return {"customer_id": self.customer_id, "cart_items": self.cart_items}

    @classmethod
    def from_dict(cls, data):
        return cls(data["customer_id"], data.get("cart_items", []))
