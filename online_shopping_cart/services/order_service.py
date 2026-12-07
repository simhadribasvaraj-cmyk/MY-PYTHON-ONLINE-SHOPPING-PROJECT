def display_orders(orders):
    if not orders:
        print("No orders found.")
        return
    for order in orders:
        order.display_order()
        print("-" * 40)
