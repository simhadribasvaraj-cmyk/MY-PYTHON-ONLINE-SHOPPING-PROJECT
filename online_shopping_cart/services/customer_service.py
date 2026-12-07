def display_customers(customers):
    if not customers:
        print("No customers found.")
        return
    print("Customer ID | Name | Phone | Address")
    for customer in customers:
        customer.display_customer()
