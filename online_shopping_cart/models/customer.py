from utils.validators import validate_non_empty, validate_phone


class Customer:
    def __init__(self, customer_id, name, phone, address):
        self.customer_id = validate_non_empty(customer_id, "Customer ID")
        self.name = validate_non_empty(name, "Customer name")
        self.phone = validate_phone(phone)
        self.address = validate_non_empty(address, "Address")

    def display_customer(self):
        print(f"{self.customer_id} | {self.name} | {self.phone} | {self.address}")

    def update_customer_details(self, name=None, phone=None, address=None):
        if name is not None:
            self.name = validate_non_empty(name, "Customer name")
        if phone is not None:
            self.phone = validate_phone(phone)
        if address is not None:
            self.address = validate_non_empty(address, "Address")

    def to_dict(self):
        return {"customer_id": self.customer_id, "name": self.name, "phone": self.phone, "address": self.address}

    @classmethod
    def from_dict(cls, data):
        return cls(data["customer_id"], data["name"], data["phone"], data["address"])

