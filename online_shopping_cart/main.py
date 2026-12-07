from models.store import Store
from services.report_service import ReportService
from services.product_service import display_products
from services.customer_service import display_customers
from services.cart_service import display_cart_summary
from services.order_service import display_orders
from utils.helpers import read_choice, pause


store = Store()
reports = ReportService(store, store.reports_dir)


def ask(prompt):
    return input(prompt).strip()


def safe_run(action, *args, **kwargs):
    try:
        return action(*args, **kwargs)
    except (ValueError, KeyError, TypeError, FileNotFoundError, PermissionError) as exc:
        print(f"Error: {exc}")
    except Exception as exc:
        print(f"Unexpected application error: {exc}")
    return None


def product_menu():
    while True:
        print("\n--- PRODUCT MANAGEMENT ---")
        print("1. Add Product")
        print("2. View All Products")
        print("3. Search Product")
        print("4. Update Product Price")
        print("5. Update Product Stock")
        print("6. Delete Product")
        print("7. Back to Main Menu")
        choice = read_choice("Enter your choice: ", {"1", "2", "3", "4", "5", "6", "7"})
        if choice == "1":
            product_id = ask("Product ID: ")
            name = ask("Product Name: ")
            category = ask("Category: ")
            price = ask("Price: ")
            stock = ask("Stock Quantity: ")
            if safe_run(store.add_product, product_id, name, category, price, stock) is not None:
                print("Product added successfully.")
        elif choice == "2":
            display_products(store.view_products())
        elif choice == "3":
            term = ask("Search name or category: ")
            results = store.search_products(term, "all")
            display_products(results)
        elif choice == "4":
            product_id = ask("Product ID: ")
            product = store.products.get(product_id)
            if product is None:
                print("Error: Product ID not found.")
            else:
                price = ask("New Price: ")
                try:
                    product.update_price(price)
                    store.save_all()
                    print("Product price updated.")
                except (ValueError, TypeError) as exc:
                    print(f"Error: {exc}")
        elif choice == "5":
            product_id = ask("Product ID: ")
            product = store.products.get(product_id)
            if product is None:
                print("Error: Product ID not found.")
            else:
                stock = ask("New Stock Quantity: ")
                try:
                    product.update_stock(stock)
                    store.save_all()
                    print("Stock quantity updated.")
                except (ValueError, TypeError) as exc:
                    print(f"Error: {exc}")
        elif choice == "6":
            product_id = ask("Product ID: ")
            safe_run(store.delete_product, product_id)
            if product_id in store.products:
                print("Product could not be deleted.")
            else:
                print("Product deleted successfully.")
        elif choice == "7":
            return
        pause()


def customer_menu():
    while True:
        print("\n--- CUSTOMER MANAGEMENT ---")
        print("1. Register Customer")
        print("2. View All Customers")
        print("3. Search Customer")
        print("4. Update Customer Details")
        print("5. Back to Main Menu")
        choice = read_choice("Enter your choice: ", {"1", "2", "3", "4", "5"})
        if choice == "1":
            customer_id = ask("Customer ID: ")
            name = ask("Full Name: ")
            phone = ask("Phone Number: ")
            address = ask("Address: ")
            if safe_run(store.register_customer, customer_id, name, phone, address) is not None:
                print("Customer registered successfully.")
        elif choice == "2":
            display_customers(store.customers.values())
        elif choice == "3":
            term = ask("Search name, ID, or phone: ").lower()
            results = [customer for customer in store.customers.values()
                       if term in customer.name.lower() or term in customer.customer_id.lower()
                       or term in customer.phone]
            display_customers(results)
        elif choice == "4":
            customer_id = ask("Customer ID: ")
            customer = store.customers.get(customer_id)
            if customer is None:
                print("Error: Customer ID not found.")
            else:
                name = ask("New name (blank to keep): ")
                phone = ask("New phone (blank to keep): ")
                address = ask("New address (blank to keep): ")
                if safe_run(customer.update_customer_details,
                            name or None, phone or None, address or None) is not None:
                    store.save_all()
                    print("Customer details updated.")
        elif choice == "5":
            return
        pause()


def browse_menu():
    while True:
        print("\n--- BROWSE AND SEARCH PRODUCTS ---")
        print("1. View Available Products")
        print("2. Search by Name")
        print("3. Search by Category")
        print("4. Back")
        choice = read_choice("Enter your choice: ", {"1", "2", "3", "4"})
        if choice == "1":
            display_products([p for p in store.products.values() if p.stock_quantity > 0])
        elif choice == "2":
            display_products(store.search_products(ask("Product name: "), "name"))
        elif choice == "3":
            display_products(store.search_products(ask("Category: "), "category"))
        elif choice == "4":
            return
        pause()


def cart_menu():
    customer_id = ask("Customer ID: ")
    if customer_id not in store.customers:
        print("Error: Customer ID not found.")
        return
    while True:
        print("\n--- SHOPPING CART ---")
        print("1. Add Product to Cart")
        print("2. View Cart")
        print("3. Update Product Quantity")
        print("4. Remove Product from Cart")
        print("5. Clear Cart")
        print("6. Calculate Subtotal")
        print("7. Back")
        choice = read_choice("Enter your choice: ", {"1", "2", "3", "4", "5", "6", "7"})
        cart = store.carts.setdefault(customer_id, __import__("models.cart", fromlist=["Cart"]).Cart(customer_id))
        if choice == "1":
            product_id = ask("Product ID: ")
            quantity = ask("Quantity: ")
            if safe_run(store.manage_cart, customer_id, "add", product_id, quantity) is not None:
                print("Product added to cart.")
        elif choice == "2":
            display_cart_summary(cart, store.products)
        elif choice == "3":
            product_id = ask("Product ID: ")
            quantity = ask("New Quantity: ")
            if safe_run(store.manage_cart, customer_id, "update", product_id, quantity) is not None:
                print("Cart quantity updated.")
        elif choice == "4":
            product_id = ask("Product ID: ")
            if safe_run(store.manage_cart, customer_id, "remove", product_id) is not None:
                print("Product removed from cart.")
        elif choice == "5":
            safe_run(store.manage_cart, customer_id, "clear")
            print("Cart cleared.")
        elif choice == "6":
            print(f"Subtotal: Rs. {cart.calculate_subtotal(store.products):.2f}")
        elif choice == "7":
            return
        pause()


def checkout_menu():
    customer_id = ask("Customer ID: ")
    customer = store.customers.get(customer_id)
    if customer is None:
        print("Error: Customer ID not found.")
        return
    cart = store.carts.get(customer_id)
    if cart is None or not cart.cart_items:
        print("Error: Cart is empty.")
        return
    customer.display_customer()
    display_cart_summary(cart, store.products)
    subtotal = cart.calculate_subtotal(store.products)
    discount, delivery, final_total = store.calculate_charges(subtotal)
    print(f"Discount: Rs. {discount:.2f}")
    print(f"Delivery charge: Rs. {delivery:.2f}")
    print(f"Final amount: Rs. {final_total:.2f}")
    print("1. Simulate Payment Success")
    print("2. Simulate Payment Failure")
    choice = read_choice("Select payment result: ", {"1", "2"})
    if choice is None:
        return
    order = safe_run(store.place_order, customer_id, choice == "1")
    if order is not None:
        print(f"Payment successful. Order placed: {order.order_id}")
    pause()


def order_menu():
    while True:
        print("\n--- ORDER MANAGEMENT ---")
        print("1. View All Orders")
        print("2. Search Order by ID")
        print("3. View Customer Order History")
        print("4. Update Order Status")
        print("5. Cancel Order")
        print("6. Back")
        choice = read_choice("Enter your choice: ", {"1", "2", "3", "4", "5", "6"})
        if choice == "1":
            display_orders(store.orders.values())
        elif choice == "2":
            order_id = ask("Order ID: ")
            order = store.orders.get(order_id)
            if order:
                order.display_order()
            else:
                print("Error: Order ID not found.")
        elif choice == "3":
            customer_id = ask("Customer ID: ")
            display_orders(store.view_order_history(customer_id))
        elif choice == "4":
            order_id = ask("Order ID: ")
            print("Statuses: Pending, Confirmed, Processing, Dispatched, Delivered")
            status = ask("New Status: ").strip()
            if safe_run(store.update_order_status, order_id, status) is not None:
                print("Order status updated.")
        elif choice == "5":
            order_id = ask("Order ID: ")
            if safe_run(store.cancel_order, order_id) is not None:
                print("Order cancelled and eligible stock restored.")
        elif choice == "6":
            return
        pause()


def reports_menu():
    while True:
        print("\n--- REPORTS AND ANALYTICS ---")
        print("1. Total Sales Report")
        print("2. Total Orders Report")
        print("3. Best-Selling Products")
        print("4. Low Stock Products")
        print("5. Out of Stock Products")
        print("6. Customer Purchase History")
        print("7. Inventory Report")
        print("8. Export Reports to CSV")
        print("9. Back")
        choice = read_choice("Enter your choice: ", {str(i) for i in range(1, 10)})
        if choice == "1":
            reports.display_summary()
        elif choice == "2":
            print(f"Total orders: {len(store.orders)}")
        elif choice == "3":
            reports.best_selling_products()
        elif choice == "4":
            reports.low_stock_products()
        elif choice == "5":
            reports.out_of_stock_products()
        elif choice == "6":
            reports.customer_purchase_history(ask("Customer ID: "))
        elif choice == "7":
            reports.inventory_report()
        elif choice == "8":
            safe_run(reports.export_reports)
        elif choice == "9":
            return
        pause()


def main():
    print("\n============================================================")
    print("       ONLINE SHOPPING CART AND ORDER MANAGEMENT SYSTEM")
    print("============================================================")
    while True:
        print("\n1. Product Management")
        print("2. Customer Registration")
        print("3. Browse and Search Products")
        print("4. Shopping Cart")
        print("5. Place Order / Checkout")
        print("6. Order Management")
        print("7. Reports and Analytics")
        print("8. Exit")
        choice = read_choice("Enter your choice: ", {str(i) for i in range(1, 9)})
        if choice == "1":
            product_menu()
        elif choice == "2":
            customer_menu()
        elif choice == "3":
            browse_menu()
        elif choice == "4":
            cart_menu()
        elif choice == "5":
            checkout_menu()
        elif choice == "6":
            order_menu()
        elif choice == "7":
            reports_menu()
        elif choice == "8":
            print("Thank you for using the system.")
            break


if __name__ == "__main__":
    main()
