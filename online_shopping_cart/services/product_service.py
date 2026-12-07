def display_products(products):
    if not products:
        print("No products found.")
        return
    print("Product ID | Name | Category | Price | Stock")
    for product in products:
        product.display_product()

