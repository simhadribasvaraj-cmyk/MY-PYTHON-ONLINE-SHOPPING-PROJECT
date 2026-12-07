# Backend Integration Mapping

| GUI Feature | Existing Backend API | Data/Service Used |
|---|---|---|
| Dashboard metrics | `ReportService.get_metrics()` | `Store.products`, `customers`, `orders` |
| Dashboard recent orders | `Store.orders` | In-memory order objects loaded from `orders.json` |
| Product list/search | `Store.view_products()`, `Store.search_products()` | `Product` and `products.json` |
| Add product | `Store.add_product()` | `Product`, `save_all()` |
| Edit product | `Product.update_price()`, `Product.update_stock()` | `save_all()` |
| Delete product | `Store.delete_product()` | Cart and active-order safety checks |
| Customer list/search | `Store.customers`, `Customer` | `customers.json` |
| Register customer | `Store.register_customer()` | `Customer`, `Cart`, `save_all()` |
| Edit customer | `Customer.update_customer_details()` | `save_all()` |
| Cart add/update/remove/clear | `Store.manage_cart()` | `Cart`, `carts.json` |
| Cart subtotal | `Cart.calculate_subtotal()` | Current catalogue prices |
| Checkout totals | `Store.calculate_charges()` | `config.py` discount/delivery rules |
| Place/simulate payment | `Store.place_order()` | Atomic stock validation and `orders.json` |
| Order list/details | `Store.orders`, `Order.display_order()` data | `orders.json` |
| Update order status | `Store.update_order_status()` | `Order.update_order_status()` |
| Cancel order | `Store.cancel_order()` | `Order.cancel_order()` and stock restoration |
| Reports | `ReportService.get_metrics()` | Existing records only |
| CSV export | `ReportService.export_reports()` | `utils/file_handler.save_csv()` |

## Shared Data Architecture

The GUI creates one `Store` instance and directly calls its existing domain methods. Both CLI and GUI read/write the same JSON files and preserve the existing JSON formats. No duplicate business logic or data store was introduced.
