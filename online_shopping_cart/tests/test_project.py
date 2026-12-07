import tempfile
import unittest
from pathlib import Path

from models.store import Store
from services.report_service import ReportService


class ProjectTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.store = Store(Path(self.temp_dir.name), seed_demo=False)

    def tearDown(self):
        self.temp_dir.cleanup()

    def add_product(self, product_id="P001", stock=10, price=100.0):
        return self.store.add_product(product_id, "Test Product", "Test", price, stock)

    def register_customer(self, customer_id="C001"):
        return self.store.register_customer(customer_id, "Test Customer", "9876543210", "Test Address")

    def test_01_add_valid_product(self):
        product = self.add_product()
        self.assertEqual(product.product_id, "P001")
        self.assertIn("P001", self.store.products)

    def test_02_duplicate_product_id_rejected(self):
        self.add_product()
        with self.assertRaises(ValueError):
            self.add_product()

    def test_03_register_customer(self):
        customer = self.register_customer()
        self.assertEqual(customer.customer_id, "C001")

    def test_04_duplicate_customer_id_rejected(self):
        self.register_customer()
        with self.assertRaises(ValueError):
            self.register_customer()

    def test_05_add_product_to_cart(self):
        self.add_product()
        self.register_customer()
        self.store.manage_cart("C001", "add", "P001", 2)
        cart = self.store.carts["C001"]
        self.assertEqual(cart.cart_items[0]["quantity"], 2)

    def test_06_reject_zero_or_negative_cart_quantity(self):
        self.add_product()
        self.register_customer()
        with self.assertRaises(ValueError):
            self.store.manage_cart("C001", "add", "P001", 0)
        with self.assertRaises(ValueError):
            self.store.manage_cart("C001", "add", "P001", -1)

    def test_07_calculate_subtotal(self):
        self.add_product(price=125.5)
        self.register_customer()
        self.store.manage_cart("C001", "add", "P001", 3)
        subtotal = self.store.carts["C001"].calculate_subtotal(self.store.products)
        self.assertEqual(subtotal, 376.5)

    def test_08_checkout_rejects_insufficient_stock(self):
        self.add_product(stock=2)
        self.register_customer()
        self.store.manage_cart("C001", "add", "P001", 2)
        self.store.products["P001"].update_stock(1)
        with self.assertRaises(ValueError):
            self.store.place_order("C001", True)
        self.assertEqual(len(self.store.orders), 0)

    def test_09_successful_order_reduces_stock(self):
        self.add_product(stock=10)
        self.register_customer()
        self.store.manage_cart("C001", "add", "P001", 3)
        order = self.store.place_order("C001", True)
        self.assertEqual(self.store.products["P001"].stock_quantity, 7)
        self.assertIn(order.order_id, self.store.orders)
        self.assertEqual(self.store.carts["C001"].cart_items, [])

    def test_10_payment_failure_does_not_reduce_stock(self):
        self.add_product(stock=10)
        self.register_customer()
        self.store.manage_cart("C001", "add", "P001", 3)
        with self.assertRaises(ValueError):
            self.store.place_order("C001", False)
        self.assertEqual(self.store.products["P001"].stock_quantity, 10)
        self.assertEqual(len(self.store.orders), 0)

    def test_11_cancel_eligible_order_restores_stock(self):
        self.add_product(stock=10)
        self.register_customer()
        self.store.manage_cart("C001", "add", "P001", 4)
        order = self.store.place_order("C001", True)
        self.store.cancel_order(order.order_id)
        self.assertEqual(self.store.products["P001"].stock_quantity, 10)
        self.assertEqual(order.status, "Cancelled")

    def test_12_cannot_cancel_after_dispatch(self):
        self.add_product(stock=10)
        self.register_customer()
        self.store.manage_cart("C001", "add", "P001", 2)
        order = self.store.place_order("C001", True)
        self.store.update_order_status(order.order_id, "Dispatched")
        with self.assertRaises(ValueError):
            self.store.cancel_order(order.order_id)

    def test_13_save_and_reload_records(self):
        self.add_product()
        self.register_customer()
        reloaded = Store(Path(self.temp_dir.name), seed_demo=False)
        self.assertIn("P001", reloaded.products)
        self.assertIn("C001", reloaded.customers)

    def test_14_missing_product_id_rejected(self):
        self.register_customer()
        with self.assertRaises(ValueError):
            self.store.manage_cart("C001", "add", "DOES-NOT-EXIST", 1)

    def test_15_reports_use_saved_records(self):
        self.add_product(stock=10)
        self.register_customer()
        self.store.manage_cart("C001", "add", "P001", 2)
        self.store.place_order("C001", True)
        reports = ReportService(self.store, Path(self.temp_dir.name) / "reports")
        metrics = reports.get_metrics()
        self.assertEqual(metrics["total_orders"], 1)
        self.assertEqual(metrics["successful_orders"], 1)
        self.assertEqual(metrics["units_sold"], 2)

    def test_16_cancelled_order_excluded_from_revenue_and_units(self):
        self.add_product(stock=10, price=100)
        self.register_customer()
        self.store.manage_cart("C001", "add", "P001", 2)
        order = self.store.place_order("C001", True)
        self.store.cancel_order(order.order_id)
        metrics = ReportService(self.store, Path(self.temp_dir.name)).get_metrics()
        self.assertEqual(metrics["total_revenue"], 0)
        self.assertEqual(metrics["units_sold"], 0)

    def test_17_search_product_by_name_case_insensitive(self):
        self.store.add_product("P100", "Wireless Mouse", "Accessories", 799, 5)
        results = self.store.search_products("WIRELESS", "name")
        self.assertEqual([product.product_id for product in results], ["P100"])

    def test_18_search_product_by_category_case_insensitive(self):
        self.store.add_product("P101", "Notebook Pack", "Stationery", 299, 10)
        results = self.store.search_products("station", "category")
        self.assertEqual([product.product_id for product in results], ["P101"])

    def test_19_search_empty_term_returns_all_products(self):
        self.store.add_product("P102", "USB Cable", "Accessories", 200, 10)
        self.store.add_product("P103", "Laptop Bag", "Bags", 1500, 3)
        results = self.store.search_products("   ", "name")
        self.assertEqual(len(results), 2)

    def test_20_search_product_by_id(self):
        self.store.add_product("P104", "Webcam", "Electronics", 2200, 4)
        results = self.store.search_products("p104", "all")
        self.assertEqual([product.product_id for product in results], ["P104"])


if __name__ == "__main__":
    unittest.main()
