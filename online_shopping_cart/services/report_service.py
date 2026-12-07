from utils.file_handler import save_csv


class ReportService:
    def __init__(self, store, reports_dir):
        self.store = store
        self.reports_dir = reports_dir

    def get_metrics(self):
        orders = list(self.store.orders.values())
        successful = [order for order in orders if order.status != "Cancelled"]
        cancelled = [order for order in orders if order.status == "Cancelled"]
        revenue = round(sum(order.total for order in successful), 2)
        units_sold = sum(item["quantity"] for order in successful for item in order.items)
        best_sellers = {}
        for order in successful:
            for item in order.items:
                best_sellers[item["product_id"]] = best_sellers.get(item["product_id"], 0) + item["quantity"]
        return {
            "total_products": len(self.store.products),
            "registered_customers": len(self.store.customers),
            "total_orders": len(orders),
            "successful_orders": len(successful),
            "cancelled_orders": len(cancelled),
            "total_revenue": revenue,
            "units_sold": units_sold,
            "best_sellers": sorted(best_sellers.items(), key=lambda pair: (-pair[1], pair[0]),
                                   ) ,
        }

    def display_summary(self):
        metrics = self.get_metrics()
        print("=== SALES AND STORE SUMMARY ===")
        print(f"Total products: {metrics['total_products']}")
        print(f"Registered customers: {metrics['registered_customers']}")
        print(f"Total orders: {metrics['total_orders']}")
        print(f"Successful orders: {metrics['successful_orders']}")
        print(f"Cancelled orders: {metrics['cancelled_orders']}")
        print(f"Total revenue (non-cancelled): Rs. {metrics['total_revenue']:.2f}")
        print(f"Total units sold: {metrics['units_sold']}")

    def best_selling_products(self):
        metrics = self.get_metrics()
        if not metrics["best_sellers"]:
            print("No successful sales recorded.")
            return
        print("Product ID | Product Name | Units Sold")
        for product_id, quantity in metrics["best_sellers"]:
            product = self.store.products.get(product_id)
            name = product.name if product else "Deleted Product"
            print(f"{product_id} | {name} | {quantity}")

    def low_stock_products(self, threshold=10):
        low = [product for product in self.store.products.values()
               if 0 < product.stock_quantity <= threshold]
        if not low:
            print("No low-stock products found.")
            return
        print("Product ID | Name | Stock")
        for product in low:
            print(f"{product.product_id} | {product.name} | {product.stock_quantity}")

    def out_of_stock_products(self):
        out = [product for product in self.store.products.values() if product.stock_quantity == 0]
        if not out:
            print("No out-of-stock products.")
            return
        print("Product ID | Name")
        for product in out:
            print(f"{product.product_id} | {product.name}")

    def customer_purchase_history(self, customer_id):
        orders = self.store.view_order_history(customer_id)
        if not orders:
            print("No purchase history for this customer.")
            return
        for order in orders:
            order.display_order()
            print("-" * 40)

    def inventory_report(self):
        print("Product ID | Name | Category | Price | Stock")
        for product in self.store.products.values():
            print(f"{product.product_id} | {product.name} | {product.category} | "
                  f"Rs. {product.price:.2f} | {product.stock_quantity}")

    def export_reports(self):
        sales_path = self.reports_dir / "sales_report.csv"
        inventory_path = self.reports_dir / "inventory_report.csv"
        order_path = self.reports_dir / "order_report.csv"

        metrics = self.get_metrics()
        sales_rows = [{
            "metric": "Total Revenue",
            "value": metrics["total_revenue"],
        }, {
            "metric": "Total Units Sold",
            "value": metrics["units_sold"],
        }, {
            "metric": "Successful Orders",
            "value": metrics["successful_orders"],
        }, {
            "metric": "Cancelled Orders",
            "value": metrics["cancelled_orders"],
        }]
        save_csv(sales_path, ["metric", "value"], sales_rows)

        inventory_rows = [{
            "product_id": product.product_id,
            "name": product.name,
            "category": product.category,
            "price": product.price,
            "stock_quantity": product.stock_quantity,
        } for product in self.store.products.values()]
        save_csv(inventory_path,
                 ["product_id", "name", "category", "price", "stock_quantity"],
                 inventory_rows)

        order_rows = []
        for order in self.store.orders.values():
            order_rows.append({
                "order_id": order.order_id,
                "customer_id": order.customer_id,
                "date": order.date,
                "status": order.status,
                "total": order.total,
                "items": "; ".join(f"{item['product_id']} x{item['quantity']}" for item in order.items),
            })
        save_csv(order_path,
                 ["order_id", "customer_id", "date", "status", "total", "items"],
                 order_rows)
        print("CSV reports exported:")
        print(f"- {sales_path}")
        print(f"- {inventory_path}")
        print(f"- {order_path}")
