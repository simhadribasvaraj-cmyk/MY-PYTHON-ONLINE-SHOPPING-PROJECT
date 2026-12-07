from datetime import datetime
import uuid

import config
from models.product import Product
from models.customer import Customer
from models.cart import Cart
from models.order import Order
from utils.file_handler import load_json, save_json


class Store:
    def __init__(self, base_dir=None, seed_demo=True):
        self.base_dir = base_dir or config.BASE_DIR
        self.data_dir = self.base_dir / "data"
        self.reports_dir = self.base_dir / "reports"
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.reports_dir.mkdir(parents=True, exist_ok=True)
        self.products_file = self.data_dir / "products.json"
        self.customers_file = self.data_dir / "customers.json"
        self.orders_file = self.data_dir / "orders.json"
        self.carts_file = self.data_dir / "carts.json"
        self.products = {}
        self.customers = {}
        self.carts = {}
        self.orders = {}
        self.load_all(seed_demo)

    def load_all(self, seed_demo=True):
        products_data = load_json(self.products_file)
        customers_data = load_json(self.customers_file)
        orders_data = load_json(self.orders_file)
        carts_data = load_json(self.carts_file)

        if seed_demo and not products_data:
            products_data = [
                {"product_id": "P001", "name": "Wireless Mouse", "category": "Accessories", "price": 799.0, "stock_quantity": 25},
                {"product_id": "P002", "name": "Mechanical Keyboard", "category": "Accessories", "price": 2499.0, "stock_quantity": 12},
                {"product_id": "P003", "name": "USB-C Hub", "category": "Accessories", "price": 1499.0, "stock_quantity": 18},
                {"product_id": "P004", "name": "Laptop Stand", "category": "Office", "price": 1299.0, "stock_quantity": 8},
                {"product_id": "P005", "name": "Notebook Pack", "category": "Stationery", "price": 299.0, "stock_quantity": 40},
            ]
        if seed_demo and not customers_data:
            customers_data = [
                {"customer_id": "C001", "name": "Aarav Sharma", "phone": "9876543210", "address": "12 MG Road, Pune"},
                {"customer_id": "C002", "name": "Meera Patel", "phone": "9123456780", "address": "44 Lake View, Ahmedabad"},
            ]

        self.products = {}
        for data in products_data:
            try:
                product = Product.from_dict(data)
                self.products[product.product_id] = product
            except (KeyError, TypeError, ValueError) as exc:
                print(f"Skipped invalid product record: {exc}")
        self.customers = {}
        for data in customers_data:
            try:
                customer = Customer.from_dict(data)
                self.customers[customer.customer_id] = customer
            except (KeyError, TypeError, ValueError) as exc:
                print(f"Skipped invalid customer record: {exc}")
        self.orders = {}
        for data in orders_data:
            try:
                order = Order.from_dict(data)
                self.orders[order.order_id] = order
            except (KeyError, TypeError, ValueError) as exc:
                print(f"Skipped invalid order record: {exc}")
        self.carts = {}
        for data in carts_data:
            try:
                cart = Cart.from_dict(data)
                self.carts[cart.customer_id] = cart
            except (KeyError, TypeError, ValueError) as exc:
                print(f"Skipped invalid cart record: {exc}")

        if seed_demo:
            self.save_all()

    def save_all(self):
        save_json(self.products_file, [item.to_dict() for item in self.products.values()])
        save_json(self.customers_file, [item.to_dict() for item in self.customers.values()])
        save_json(self.orders_file, [item.to_dict() for item in self.orders.values()])
        save_json(self.carts_file, [item.to_dict() for item in self.carts.values()])

    def add_product(self, product_id, name, category, price, stock_quantity):
        product_id = str(product_id).strip()
        if product_id in self.products:
            raise ValueError("Product ID already exists.")
        product = Product(product_id, name, category, price, stock_quantity)
        self.products[product_id] = product
        self.save_all()
        return product

    def view_products(self):
        return list(self.products.values())

    def search_products(self, term, by="name"):
        term = str(term).strip().lower()
        if not term:
            return self.view_products()
        if by not in ("name", "category", "all"):
            raise ValueError("Search type must be name, category, or all.")
        if by == "all":
            return [
                product for product in self.products.values()
                if term in product.product_id.lower()
                or term in product.name.lower()
                or term in product.category.lower()
            ]
        return [product for product in self.products.values()
                if term in (product.name if by == "name" else product.category).lower()]

    def delete_product(self, product_id):
        product_id = str(product_id)
        if product_id not in self.products:
            raise ValueError("Product ID not found.")
        for cart in self.carts.values():
            if any(item["product_id"] == product_id for item in cart.cart_items):
                raise ValueError("Product cannot be deleted while it is in a cart.")
        for order in self.orders.values():
            if order.status not in ("Cancelled", "Delivered") and any(item["product_id"] == product_id for item in order.items):
                raise ValueError("Product cannot be deleted while it is part of an active order.")
        del self.products[product_id]
        self.save_all()

    def register_customer(self, customer_id, name, phone, address):
        customer_id = str(customer_id).strip()
        if customer_id in self.customers:
            raise ValueError("Customer ID already exists.")
        customer = Customer(customer_id, name, phone, address)
        self.customers[customer_id] = customer
        self.carts.setdefault(customer_id, Cart(customer_id))
        self.save_all()
        return customer

    def manage_cart(self, customer_id, action, product_id=None, quantity=None):
        customer_id = str(customer_id)
        if customer_id not in self.customers:
            raise ValueError("Customer ID not found.")
        cart = self.carts.setdefault(customer_id, Cart(customer_id))
        if action == "add":
            result = cart.add_item(product_id, quantity, self.products)
        elif action == "remove":
            result = cart.remove_item(product_id)
        elif action == "update":
            result = cart.update_quantity(product_id, quantity, self.products)
        elif action == "clear":
            cart.clear_cart()
            result = True
        else:
            raise ValueError("Invalid cart action.")
        self.save_all()
        return result

    def calculate_charges(self, subtotal):
        discount = 0.0
        if subtotal >= config.DISCOUNT_THRESHOLD:
            discount = round(subtotal * config.DISCOUNT_RATE, 2)
        delivery = 0.0 if subtotal >= config.FREE_DELIVERY_THRESHOLD else config.DELIVERY_CHARGE
        final_total = round(subtotal - discount + delivery, 2)
        return discount, delivery, final_total

    def place_order(self, customer_id, payment_succeeded):
        customer_id = str(customer_id)
        if customer_id not in self.customers:
            raise ValueError("Customer ID not found.")
        cart = self.carts.get(customer_id, Cart(customer_id))
        if not cart.cart_items:
            raise ValueError("Cannot place an order with an empty cart.")
        for item in cart.cart_items:
            product = self.products.get(item["product_id"])
            if product is None:
                raise ValueError(f"Product {item['product_id']} no longer exists.")
            if not product.check_availability(item["quantity"]):
                raise ValueError(f"Insufficient stock for {product.name}.")
        if not payment_succeeded:
            raise ValueError("Payment failed. No stock was changed and no order was created.")

        subtotal = cart.calculate_subtotal(self.products)
        discount, delivery, final_total = self.calculate_charges(subtotal)
        order_items = []
        for item in cart.cart_items:
            product = self.products[item["product_id"]]
            order_items.append({
                "product_id": product.product_id,
                "name": product.name,
                "quantity": item["quantity"],
                "unit_price": product.price,
            })
        order_id = "ORD-" + datetime.now().strftime("%Y%m%d") + "-" + uuid.uuid4().hex[:8].upper()
        order = Order(order_id, customer_id, order_items, final_total)
        order.subtotal = subtotal
        order.discount = discount
        order.delivery_charge = delivery

        for item in cart.cart_items:
            product = self.products[item["product_id"]]
            product.update_stock(product.stock_quantity - item["quantity"])
        self.orders[order_id] = order
        cart.clear_cart()
        self.save_all()
        return order

    def cancel_order(self, order_id):
        order_id = str(order_id)
        order = self.orders.get(order_id)
        if order is None:
            raise ValueError("Order ID not found.")
        order.cancel_order()
        if not order.stock_restored:
            for item in order.items:
                product = self.products.get(item["product_id"])
                if product:
                    product.update_stock(product.stock_quantity + item["quantity"])
            order.stock_restored = True
        self.save_all()
        return order

    def update_order_status(self, order_id, status):
        order = self.orders.get(str(order_id))
        if order is None:
            raise ValueError("Order ID not found.")
        order.update_order_status(status)
        self.save_all()

    def view_order_history(self, customer_id):
        customer_id = str(customer_id)
        return [order for order in self.orders.values() if order.customer_id == customer_id]

