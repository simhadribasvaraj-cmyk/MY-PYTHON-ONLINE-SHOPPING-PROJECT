def display_cart_summary(cart, products):
    cart.display_cart(products)
    print(f"Subtotal: Rs. {cart.calculate_subtotal(products):.2f}")
