from datetime import datetime
import uuid


class Order:
    VALID_STATUSES = ("Pending", "Confirmed", "Processing", "Dispatched", "Delivered", "Cancelled")

    def __init__(self, order_id, customer_id, items, total, date=None, status="Pending", stock_restored=False):
        self.order_id = str(order_id)
        self.customer_id = str(customer_id)
        self.items = items if isinstance(items, list) else []
        self.total = round(float(total), 2)
        self.date = date or datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.status = status if status in self.VALID_STATUSES else "Pending"
        self.stock_restored = bool(stock_restored)

    def generate_order_id(self):
        if not self.order_id:
            self.order_id = "ORD-" + datetime.now().strftime("%Y%m%d") + "-" + uuid.uuid4().hex[:8].upper()
        return self.order_id

    def calculate_total(self):
        self.total = round(sum(item["unit_price"] * item["quantity"] for item in self.items), 2)
        return self.total

    def display_order(self):
        print(f"Order ID: {self.order_id}")
        print(f"Customer ID: {self.customer_id}")
        print(f"Date: {self.date}")
        print(f"Status: {self.status}")
        for item in self.items:
            print(f"  {item['product_id']} | {item['name']} | Qty: {item['quantity']} | "
                  f"Rs. {item['unit_price']:.2f}")
        print(f"Final Total: Rs. {self.total:.2f}")

    def cancel_order(self):
        if self.status in ("Dispatched", "Delivered", "Cancelled"):
            raise ValueError("This order cannot be cancelled.")
        self.status = "Cancelled"
        return True

    def update_order_status(self, status):
        if status not in self.VALID_STATUSES:
            raise ValueError("Invalid order status.")
        if self.status == "Cancelled":
            raise ValueError("A cancelled order cannot be updated.")
        self.status = status

    def to_dict(self):
        return {"order_id": self.order_id, "customer_id": self.customer_id, "items": self.items,
                "total": self.total, "date": self.date, "status": self.status,
                "stock_restored": self.stock_restored}

    @classmethod
    def from_dict(cls, data):
        return cls(data["order_id"], data["customer_id"], data["items"], data["total"],
                   data.get("date"), data.get("status", "Pending"), data.get("stock_restored", False))
