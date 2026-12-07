import tkinter as tk
from tkinter import ttk, messagebox, filedialog

from models.store import Store
from services.report_service import ReportService
from models.order import Order
import config
from utils.validators import validate_non_empty


COLORS = {
    "navy": "#0F172A",
    "navy_light": "#1E293B",
    "pink": "#FF3F6C",
    "pink_dark": "#E72E57",
    "blue": "#2874F0",
    "blue_light": "#EAF2FF",
    "background": "#F6F7FB",
    "panel": "#FFFFFF",
    "text": "#282C3F",
    "muted": "#696B79",
    "border": "#E7E7E7",
    "green": "#149B6B",
    "orange": "#FF9F00",
    "red": "#FF3F6C",
    "cream": "#FFF1F5",
}


class EntryDialog(tk.Toplevel):
    def __init__(self, parent, title, fields, values=None):
        super().__init__(parent)
        self.title(title)
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()
        self.result = None
        values = values or {}

        body = tk.Frame(self, bg=COLORS["panel"], padx=24, pady=20)
        body.pack(fill="both", expand=True)
        self.entries = {}
        for index, (label, key) in enumerate(fields):
            tk.Label(body, text=label, bg=COLORS["panel"], fg=COLORS["text"],
                     font=("Segoe UI", 10)).grid(row=index, column=0, sticky="w", pady=5)
            entry = tk.Entry(body, width=34, relief="solid", bd=1)
            entry.grid(row=index, column=1, pady=5, padx=(12, 0), ipady=5)
            entry.insert(0, str(values.get(key, "")))
            self.entries[key] = entry

        buttons = tk.Frame(body, bg=COLORS["panel"])
        buttons.grid(row=len(fields), column=0, columnspan=2, pady=(16, 0), sticky="e")
        tk.Button(buttons, text="Cancel", command=self.destroy, width=12,
                  relief="flat", bg=COLORS["background"], fg=COLORS["text"]).pack(side="left", padx=5)
        tk.Button(buttons, text="Save", command=self.save, width=12,
                  relief="flat", bg=COLORS["blue"], fg="white").pack(side="left")

        self.bind("<Return>", lambda event: self.save())
        self.entries[next(iter(self.entries))].focus_set()
        self.wait_window()

    def save(self):
        self.result = {key: entry.get().strip() for key, entry in self.entries.items()}
        if any(not value for value in self.result.values()):
            messagebox.showwarning("Validation", "All fields are required.", parent=self)
            return
        self.destroy()


class ShoppingApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("MYSHOP - Online Shopping Cart")
        self.geometry("1280x820")
        self.minsize(980, 650)
        self.configure(bg=COLORS["background"])

        self.store = Store()
        self.reports = ReportService(self.store, self.store.reports_dir)
        self.pages = {}
        self.active_page = None

        self.configure_styles()
        self.create_layout()
        self.create_sidebar()
        self.create_header()
        self.create_pages()
        self.show_page("Dashboard")

    def configure_styles(self):
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("Treeview",
                        background="white",
                        fieldbackground="white",
                        foreground=COLORS["text"],
                        rowheight=32,
                        borderwidth=0,
                        font=("Segoe UI", 9))
        style.configure("Treeview.Heading",
                        background="#EAECF0",
                        foreground=COLORS["text"],
                        relief="flat",
                        font=("Segoe UI", 9, "bold"))
        style.map("Treeview", background=[("selected", COLORS["blue_light"])],
                  foreground=[("selected", COLORS["text"])])
        style.configure("TNotebook", background=COLORS["background"], borderwidth=0)
        style.configure("TNotebook.Tab", padding=(12, 8))

    def create_layout(self):
        self.sidebar = tk.Frame(self, bg="white", height=118)
        self.sidebar.pack(side="top", fill="x")
        self.sidebar.pack_propagate(False)

        self.main = tk.Frame(self, bg=COLORS["background"])
        self.main.pack(fill="both", expand=True)

        self.header = tk.Frame(self.main, bg="white", height=62)
        self.header.pack(fill="x")
        self.header.pack_propagate(False)

        self.content = tk.Frame(self.main, bg=COLORS["background"])
        self.content.pack(fill="both", expand=True, padx=24, pady=20)

    def create_sidebar(self):
        top = tk.Frame(self.sidebar, bg="white", height=72)
        top.pack(fill="x")
        tk.Label(top, text="MY", bg="white", fg=COLORS["pink"],
                 font=("Segoe UI", 22, "bold")).pack(side="left", padx=(22, 0), pady=12)
        tk.Label(top, text="SHOP", bg="white", fg=COLORS["text"],
                 font=("Segoe UI", 22, "bold")).pack(side="left", pady=12)

        search = tk.Frame(top, bg="#F5F5F6", padx=10)
        search.pack(side="left", fill="x", expand=True, padx=(36, 18), pady=16)
        tk.Label(search, text="  SEARCH", bg="#F5F5F6", fg=COLORS["muted"],
                 font=("Segoe UI", 9)).pack(side="left")
        self.global_search = tk.Entry(search, bg="#F5F5F6", fg=COLORS["text"],
                                      relief="flat", bd=0, font=("Segoe UI", 10))
        self.global_search.pack(side="left", fill="x", expand=True, ipady=7, padx=8)
        self.global_search.bind("<Return>", lambda event: self.show_page("Products"))
        tk.Button(search, text="SEARCH", command=lambda: self.show_page("Products"),
                  bg=COLORS["pink"], fg="white", relief="flat", padx=12,
                  font=("Segoe UI", 8, "bold")).pack(side="right")

        tk.Button(top, text="PROFILE", bg="white", fg=COLORS["text"],
                  relief="flat", padx=10, font=("Segoe UI", 8, "bold"),
                  command=lambda: self.show_page("Customers")).pack(side="right", pady=12)
        tk.Button(top, text="BAG", bg="white", fg=COLORS["text"],
                  relief="flat", padx=14, font=("Segoe UI", 8, "bold"),
                  command=lambda: self.show_page("Cart")).pack(side="right", pady=12)

        items = [
            ("Dashboard", "Dashboard"),
            ("SHOP", "Products"),
            ("NEW ARRIVALS", "Products"),
            ("ACCESSORIES", "Products"),
            ("Customers", "Customers"),
            ("ORDERS", "Orders"),
            ("OFFERS", "Reports"),
        ]
        self.nav_buttons = {}
        nav = tk.Frame(self.sidebar, bg="white", height=46)
        nav.pack(fill="x")
        for label, page in items:
            button = tk.Button(
                nav, text=label, padx=16,
                bg="white", fg=COLORS["text"], activebackground="white",
                activeforeground=COLORS["pink"], relief="flat", bd=0, cursor="hand2",
                font=("Segoe UI", 9, "bold"),
                command=lambda p=page: self.show_page(p),
            )
            button.pack(side="left", pady=8)
            self.nav_buttons[page] = button

        tk.Button(nav, text="EXIT", padx=16,
                  bg="white", fg=COLORS["muted"], activebackground="white",
                  activeforeground=COLORS["pink"], relief="flat", bd=0, cursor="hand2",
                  command=self.destroy).pack(side="right", pady=8)

    def create_header(self):
        self.page_title = tk.Label(self.header, text="", bg="white", fg=COLORS["text"],
                                   font=("Segoe UI", 16, "bold"))
        self.page_title.pack(side="left", padx=24, pady=16)
        tk.Label(self.header, text="SALE  •  EXTRA DISCOUNTS  •  FREE DELIVERY ABOVE Rs. 5000",
                 bg="#FFF1F5", fg=COLORS["pink_dark"], font=("Segoe UI", 9, "bold"),
                 padx=18, pady=8).pack(side="right", padx=24, pady=12)

    def show_page(self, name):
        if self.active_page:
            self.active_page.pack_forget()
        for page, button in self.nav_buttons.items():
            button.configure(bg="white", fg=COLORS["text"])
        if name in self.nav_buttons:
            self.nav_buttons[name].configure(fg=COLORS["pink"])
        self.active_page = self.pages[name]
        self.page_title.configure(text=name)
        self.active_page.pack(fill="both", expand=True)
        refresh = getattr(self.active_page, "refresh", None)
        if refresh:
            refresh()
        if name == "Products" and hasattr(self, "global_search"):
            term = self.global_search.get().strip()
            if term:
                self.active_page.search_var.set(term)
                self.active_page.search()

    def create_pages(self):
        page_classes = {
            "Dashboard": DashboardPage,
            "Products": ProductsPage,
            "Customers": CustomersPage,
            "Cart": CartPage,
            "Checkout": CheckoutPage,
            "Orders": OrdersPage,
            "Reports": ReportsPage,
        }
        for name, cls in page_classes.items():
            page = cls(self.content, self)
            self.pages[name] = page

    def success(self, message):
        messagebox.showinfo("Success", message, parent=self)

    def error(self, exc):
        messagebox.showerror("Error", str(exc), parent=self)

    def make_tree(self, parent, columns, widths=None, height=12):
        frame = tk.Frame(parent, bg=COLORS["panel"])
        frame.pack(fill="both", expand=True)
        tree = ttk.Treeview(frame, columns=[key for key, _ in columns],
                            show="headings", height=height)
        for key, heading in columns:
            tree.heading(key, text=heading)
            tree.column(key, width=(widths or {}).get(key, 120),
                        anchor="w", stretch=True)
        yscroll = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
        xscroll = ttk.Scrollbar(frame, orient="horizontal", command=tree.xview)
        tree.configure(yscrollcommand=yscroll.set, xscrollcommand=xscroll.set)
        tree.grid(row=0, column=0, sticky="nsew")
        yscroll.grid(row=0, column=1, sticky="ns")
        xscroll.grid(row=1, column=0, sticky="ew")
        frame.grid_rowconfigure(0, weight=1)
        frame.grid_columnconfigure(0, weight=1)
        return tree


class BasePage(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg=COLORS["background"])
        self.app = app
        self.store = app.store

    def panel(self):
        panel = tk.Frame(self, bg=COLORS["panel"], bd=0)
        panel.pack(fill="both", expand=True)
        return panel

    def toolbar(self, parent):
        return tk.Frame(parent, bg=COLORS["panel"], height=58)


class DashboardPage(BasePage):
    def refresh(self):
        for widget in self.winfo_children():
            widget.destroy()
        metrics = self.app.reports.get_metrics()

        hero = tk.Frame(self, bg=COLORS["pink"], height=150)
        hero.pack(fill="x", pady=(0, 18))
        hero.pack_propagate(False)
        left = tk.Frame(hero, bg=COLORS["pink"])
        left.pack(side="left", fill="both", expand=True, padx=28)
        tk.Label(left, text="TRENDING NOW", bg=COLORS["pink"], fg="white",
                 font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(18, 4))
        tk.Label(left, text="Discover Everyday Deals", bg=COLORS["pink"], fg="white",
                 font=("Segoe UI", 24, "bold")).pack(anchor="w")
        tk.Label(left, text="Popular picks  •  Great prices  •  Free delivery",
                 bg=COLORS["pink"], fg="#FFE8EF", font=("Segoe UI", 10)).pack(anchor="w", pady=(8, 0))
        tk.Button(left, text="SHOP NOW", command=lambda: self.app.show_page("Products"),
                  bg="white", fg=COLORS["pink"], relief="flat", padx=16, pady=5,
                  font=("Segoe UI", 9, "bold"), cursor="hand2").pack(anchor="w", pady=(12, 0))

        stats = tk.Frame(self, bg=COLORS["background"])
        stats.pack(fill="x")
        cards = [
            ("TOTAL REVENUE", f"Rs. {metrics['total_revenue']:,.0f}", COLORS["pink"]),
            ("PRODUCTS", str(metrics["total_products"]), COLORS["blue"]),
            ("CUSTOMERS", str(metrics["registered_customers"]), COLORS["orange"]),
            ("ORDERS", str(metrics["total_orders"]), COLORS["green"]),
        ]
        for title, value, color in cards:
            card = tk.Frame(stats, bg="white", highlightbackground=COLORS["border"], highlightthickness=1)
            card.pack(side="left", fill="both", expand=True, padx=(0, 10))
            tk.Frame(card, bg=color, height=5).pack(fill="x")
            tk.Label(card, text=title, bg="white", fg=COLORS["muted"],
                     font=("Segoe UI", 8, "bold")).pack(anchor="w", padx=14, pady=(12, 2))
            tk.Label(card, text=value, bg="white", fg=COLORS["text"],
                     font=("Segoe UI", 16, "bold")).pack(anchor="w", padx=14, pady=(0, 12))

        content = tk.Frame(self, bg=COLORS["background"])
        content.pack(fill="both", expand=True, pady=(18, 0))

        popular = tk.Frame(content, bg="white", highlightbackground=COLORS["border"], highlightthickness=1)
        popular.pack(side="left", fill="both", expand=True, padx=(0, 10))
        tk.Label(popular, text="Popular Products", bg="white", fg=COLORS["text"],
                 font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=16, pady=(14, 8))
        product_frame = tk.Frame(popular, bg="white")
        product_frame.pack(fill="both", expand=True, padx=12)
        for index, product in enumerate(self.store.view_products()[:4]):
            card = tk.Frame(product_frame, bg="#FAFAFA", highlightbackground=COLORS["border"],
                            highlightthickness=1)
            card.grid(row=0, column=index, sticky="nsew", padx=5, pady=5)
            product_frame.grid_columnconfigure(index, weight=1)
            tk.Label(card, text="NEW", bg=COLORS["cream"], fg=COLORS["pink_dark"],
                     font=("Segoe UI", 7, "bold")).pack(anchor="w", padx=8, pady=(8, 16))
            tk.Label(card, text=product.name, bg="#FAFAFA", fg=COLORS["text"],
                     font=("Segoe UI", 9, "bold"), wraplength=130).pack(anchor="w", padx=8)
            tk.Label(card, text=f"Rs. {product.price:,.0f}", bg="#FAFAFA", fg=COLORS["text"],
                     font=("Segoe UI", 11, "bold")).pack(anchor="w", padx=8, pady=(8, 4))
            tk.Label(card, text=f"{product.stock_quantity} in stock", bg="#FAFAFA",
                     fg=COLORS["muted"], font=("Segoe UI", 8)).pack(anchor="w", padx=8, pady=(0, 8))

        alerts = tk.Frame(content, bg="white", highlightbackground=COLORS["border"], highlightthickness=1)
        alerts.pack(side="left", fill="both", expand=True)
        tk.Label(alerts, text="Live Store Status", bg="white", fg=COLORS["text"],
                 font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=16, pady=(14, 8))
        low = [p for p in self.store.products.values() if 0 < p.stock_quantity <= 10]
        out = [p for p in self.store.products.values() if p.stock_quantity == 0]
        tk.Label(alerts, text=f"{len(low)} LOW STOCK", bg="#FFF7ED", fg="#C2410C",
                 font=("Segoe UI", 10, "bold"), anchor="w", padx=12, pady=10).pack(fill="x", padx=16, pady=4)
        tk.Label(alerts, text=f"{len(out)} OUT OF STOCK", bg="#FFF1F5", fg=COLORS["pink_dark"],
                 font=("Segoe UI", 10, "bold"), anchor="w", padx=12, pady=10).pack(fill="x", padx=16, pady=4)


class ProductsPage(BasePage):
    def refresh(self):
        for widget in self.winfo_children():
            widget.destroy()
        panel = tk.Frame(self, bg=COLORS["background"])
        panel.pack(fill="both", expand=True)

        toolbar = tk.Frame(panel, bg="white", height=58)
        toolbar.pack(fill="x", pady=(0, 12))
        tk.Label(toolbar, text="Find your product", bg="white", fg=COLORS["text"],
                 font=("Segoe UI", 11, "bold")).pack(side="left", padx=14)
        self.search_var = tk.StringVar()
        entry = tk.Entry(toolbar, textvariable=self.search_var, width=28, relief="solid", bd=1)
        entry.pack(side="left", ipady=6, padx=8)
        entry.bind("<Return>", lambda event: self.search())
        tk.Button(toolbar, text="Search", command=self.search, bg=COLORS["text"],
                  fg="white", relief="flat", padx=12).pack(side="left")
        tk.Button(toolbar, text="+ Add", command=self.add_product, bg=COLORS["pink"],
                  fg="white", relief="flat", padx=14).pack(side="right", padx=(5, 14))
        tk.Button(toolbar, text="Edit", command=self.edit_product, bg="#F1F1F1",
                  fg=COLORS["text"], relief="flat", padx=12).pack(side="right", padx=6)
        tk.Button(toolbar, text="Delete", command=self.delete_product, bg="#FEF3F2",
                  fg=COLORS["red"], relief="flat", padx=12).pack(side="right")

        chips = tk.Frame(panel, bg=COLORS["background"])
        chips.pack(fill="x", pady=(0, 10))
        tk.Button(chips, text="ALL", command=lambda: self.load_rows(self.store.view_products()),
                  bg=COLORS["text"], fg="white", relief="flat", padx=14).pack(side="left", padx=(0, 6))
        categories = sorted(set(product.category for product in self.store.view_products()))
        for category in categories:
            tk.Button(chips, text=category.upper(),
                      command=lambda c=category: self.load_rows(
                          [p for p in self.store.view_products() if p.category.lower() == c.lower()]
                      ),
                      bg="white", fg=COLORS["text"], relief="flat", padx=14,
                      highlightbackground=COLORS["border"], highlightthickness=1).pack(side="left", padx=6)

        self.grid_canvas = tk.Canvas(panel, bg=COLORS["background"], highlightthickness=0)
        grid_scroll = ttk.Scrollbar(panel, orient="vertical", command=self.grid_canvas.yview)
        self.grid_canvas.configure(yscrollcommand=grid_scroll.set)
        grid_scroll.pack(side="right", fill="y")
        self.grid_canvas.pack(side="left", fill="both", expand=True)
        self.products_grid = tk.Frame(self.grid_canvas, bg=COLORS["background"])
        self.grid_window = self.grid_canvas.create_window((0, 0), window=self.products_grid, anchor="nw")
        self.products_grid.bind("<Configure>",
                                lambda event: self.grid_canvas.configure(scrollregion=self.grid_canvas.bbox("all")))
        self.grid_canvas.bind("<Configure>",
                              lambda event: self.grid_canvas.itemconfigure(self.grid_window, width=event.width))
        self.selected_product_id = tk.StringVar(value="")
        self.load_rows(self.store.view_products())

    def load_rows(self, products):
        for widget in self.products_grid.winfo_children():
            widget.destroy()
        if not products:
            tk.Label(self.products_grid, text="No products found", bg=COLORS["background"],
                     fg=COLORS["muted"], font=("Segoe UI", 12)).pack(pady=60)
            return
        for index, product in enumerate(products):
            row, column = divmod(index, 3)
            card = tk.Frame(self.products_grid, bg="white", highlightbackground=COLORS["border"],
                            highlightthickness=1, padx=12, pady=12)
            card.grid(row=row, column=column, sticky="nsew", padx=8, pady=8)
            self.products_grid.grid_columnconfigure(column, weight=1)
            tk.Label(card, text=product.category.upper(), bg="white", fg=COLORS["pink_dark"],
                     font=("Segoe UI", 8, "bold")).pack(anchor="w")
            tk.Label(card, text=product.name, bg="white", fg=COLORS["text"],
                     font=("Segoe UI", 12, "bold"), wraplength=220).pack(anchor="w", pady=(18, 4))
            tk.Label(card, text=f"Rs. {product.price:,.2f}", bg="white", fg=COLORS["text"],
                     font=("Segoe UI", 13, "bold")).pack(anchor="w")
            stock_color = COLORS["red"] if product.stock_quantity == 0 else (
                COLORS["orange"] if product.stock_quantity <= 10 else COLORS["green"]
            )
            tk.Label(card, text=f"{product.stock_quantity} in stock", bg="white",
                     fg=stock_color, font=("Segoe UI", 8, "bold")).pack(anchor="w", pady=(6, 10))
            actions = tk.Frame(card, bg="white")
            actions.pack(fill="x")
            tk.Button(actions, text="SELECT",
                      command=lambda p=product.product_id: self.selected_product_id.set(p),
                      bg="#F1F1F1", fg=COLORS["text"], relief="flat").pack(side="left", fill="x", expand=True)
            tk.Button(actions, text="ADD TO BAG",
                      command=lambda p=product.product_id: self.quick_add(p),
                      bg=COLORS["pink"], fg="white", relief="flat").pack(side="left", fill="x", expand=True, padx=(6, 0))

    def search(self):
        term = self.search_var.get().strip()
        if not term:
            self.load_rows(self.store.view_products())
            return
        results = self.store.search_products(term, "all")
        self.load_rows(results)

    def selected_id(self):
        product_id = self.selected_product_id.get()
        if not product_id:
            messagebox.showwarning("Selection", "Select a product first.", parent=self.app)
            return None
        return product_id

    def quick_add(self, product_id):
        if not self.store.customers:
            self.app.error("Register a customer before adding products to a cart.")
            return
        customer_id = next(iter(self.store.customers))
        try:
            self.store.manage_cart(customer_id, "add", product_id, 1)
            self.app.success(f"{product_id} added to the bag for {customer_id}.")
        except (ValueError, KeyError, TypeError, PermissionError) as exc:
            self.app.error(exc)

    def add_product(self):
        dialog = EntryDialog(self.app, "Add Product",
                             [("Product ID", "id"), ("Name", "name"),
                              ("Category", "category"), ("Price", "price"), ("Stock", "stock")])
        if dialog.result:
            try:
                data = dialog.result
                self.store.add_product(data["id"], data["name"], data["category"],
                                       data["price"], data["stock"])
                self.app.success("Product added successfully.")
                self.refresh()
            except (ValueError, KeyError, TypeError, PermissionError) as exc:
                self.app.error(exc)

    def edit_product(self):
        product_id = self.selected_id()
        if not product_id:
            return
        product = self.store.products[product_id]
        dialog = EntryDialog(self.app, "Edit Product",
                             [("Name", "name"), ("Category", "category"),
                              ("Price", "price"), ("Stock", "stock")],
                             {"name": product.name, "category": product.category,
                              "price": product.price, "stock": product.stock_quantity})
        if dialog.result:
            try:
                product.name = validate_non_empty(dialog.result["name"], "Product name")
                product.category = validate_non_empty(dialog.result["category"], "Category")
                product.update_price(dialog.result["price"])
                product.update_stock(dialog.result["stock"])
                self.store.save_all()
                self.app.success("Product updated successfully.")
                self.refresh()
            except (ValueError, KeyError, TypeError, PermissionError) as exc:
                self.app.error(exc)

    def delete_product(self):
        product_id = self.selected_id()
        if not product_id:
            return
        if not messagebox.askyesno("Delete", f"Delete product {product_id}?",
                                   parent=self.app):
            return
        try:
            self.store.delete_product(product_id)
            self.app.success("Product deleted.")
            self.refresh()
        except (ValueError, PermissionError) as exc:
            self.app.error(exc)


class CustomersPage(BasePage):
    def refresh(self):
        for widget in self.winfo_children():
            widget.destroy()
        panel = self.panel()
        toolbar = tk.Frame(panel, bg="white", height=58)
        toolbar.pack(fill="x", padx=12, pady=12)
        tk.Label(toolbar, text="Search", bg="white", fg=COLORS["muted"]).pack(side="left")
        self.search_var = tk.StringVar()
        entry = tk.Entry(toolbar, textvariable=self.search_var, width=28, relief="solid", bd=1)
        entry.pack(side="left", ipady=4, padx=8)
        entry.bind("<Return>", lambda event: self.search())
        tk.Button(toolbar, text="Search", command=self.search, bg=COLORS["navy_light"],
                  fg="white", relief="flat", padx=12).pack(side="left")
        tk.Button(toolbar, text="+ Register", command=self.add_customer, bg=COLORS["blue"],
                  fg="white", relief="flat", padx=14).pack(side="right")
        tk.Button(toolbar, text="Edit", command=self.edit_customer, bg=COLORS["background"],
                  fg=COLORS["text"], relief="flat", padx=12).pack(side="right", padx=6)

        columns = (("id", "Customer ID"), ("name", "Name"), ("phone", "Phone"), ("address", "Address"))
        self.tree = self.app.make_tree(panel, columns,
                                       {"id": 120, "name": 220, "phone": 150, "address": 280})
        self.load_rows(list(self.store.customers.values()))

    def load_rows(self, customers):
        for row in self.tree.get_children():
            self.tree.delete(row)
        for customer in customers:
            self.tree.insert("", "end", values=(customer.customer_id, customer.name,
                                                customer.phone, customer.address))

    def search(self):
        term = self.search_var.get().strip().lower()
        if not term:
            self.load_rows(list(self.store.customers.values()))
            return
        results = [c for c in self.store.customers.values()
                   if term in c.customer_id.lower() or term in c.name.lower()
                   or term in c.phone]
        self.load_rows(results)

    def selected_id(self):
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("Selection", "Select a customer first.", parent=self.app)
            return None
        return self.tree.item(selection[0], "values")[0]

    def add_customer(self):
        dialog = EntryDialog(self.app, "Register Customer",
                             [("Customer ID", "id"), ("Full Name", "name"),
                              ("Phone", "phone"), ("Address", "address")])
        if dialog.result:
            try:
                data = dialog.result
                self.store.register_customer(data["id"], data["name"], data["phone"], data["address"])
                self.app.success("Customer registered successfully.")
                self.refresh()
            except (ValueError, KeyError, TypeError, PermissionError) as exc:
                self.app.error(exc)


class CartPage(BasePage):
    def refresh(self):
        for widget in self.winfo_children():
            widget.destroy()
        panel = self.panel()
        toolbar = tk.Frame(panel, bg="white", height=60)
        toolbar.pack(fill="x", padx=12, pady=12)

        tk.Label(toolbar, text="Customer", bg="white", fg=COLORS["muted"]).pack(side="left")
        ids = list(self.store.customers.keys())
        self.customer_var = tk.StringVar(value=ids[0] if ids else "")
        customer_box = ttk.Combobox(toolbar, textvariable=self.customer_var, values=ids,
                                    state="readonly", width=18)
        customer_box.pack(side="left", padx=8)
        customer_box.bind("<<ComboboxSelected>>", lambda event: self.load_cart())

        tk.Label(toolbar, text="Product", bg="white", fg=COLORS["muted"]).pack(side="left", padx=(12, 0))
        product_ids = list(self.store.products.keys())
        self.product_var = tk.StringVar(value=product_ids[0] if product_ids else "")
        ttk.Combobox(toolbar, textvariable=self.product_var, values=product_ids,
                     state="readonly", width=16).pack(side="left", padx=8)
        tk.Label(toolbar, text="Qty", bg="white", fg=COLORS["muted"]).pack(side="left")
        self.quantity_var = tk.StringVar(value="1")
        tk.Entry(toolbar, textvariable=self.quantity_var, width=7, relief="solid", bd=1).pack(
            side="left", padx=8, ipady=4)

        tk.Button(toolbar, text="Add", command=self.add_item, bg=COLORS["blue"],
                  fg="white", relief="flat", padx=14).pack(side="left")
        tk.Button(toolbar, text="Update", command=self.update_item, bg=COLORS["background"],
                  fg=COLORS["text"], relief="flat", padx=12).pack(side="left", padx=6)
        tk.Button(toolbar, text="Remove", command=self.remove_item, bg="#FEF3F2",
                  fg=COLORS["red"], relief="flat", padx=12).pack(side="left")
        tk.Button(toolbar, text="Clear", command=self.clear_cart, bg=COLORS["navy_light"],
                  fg="white", relief="flat", padx=12).pack(side="right")

        columns = (
            ("id", "Product ID"), ("name", "Product"), ("quantity", "Quantity"),
            ("price", "Unit Price"), ("total", "Total"),
        )
        self.tree = self.app.make_tree(panel, columns,
                                       {"id": 110, "name": 220, "quantity": 100,
                                        "price": 130, "total": 130})
        self.subtotal_label = tk.Label(panel, text="Subtotal: Rs. 0.00",
                                       bg="white", fg=COLORS["text"],
                                       font=("Segoe UI", 12, "bold"), anchor="e")
        self.subtotal_label.pack(fill="x", padx=16, pady=12)
        self.load_cart()

    def load_cart(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        customer_id = self.customer_var.get()
        cart = self.store.carts.get(customer_id)
        if cart is None:
            cart = None
            subtotal = 0.0
        else:
            subtotal = cart.calculate_subtotal(self.store.products)
            for item in cart.cart_items:
                product = self.store.products.get(item["product_id"])
                if product:
                    self.tree.insert("", "end", values=(
                        product.product_id, product.name, item["quantity"],
                        f"Rs. {product.price:,.2f}",
                        f"Rs. {product.price * item['quantity']:,.2f}",
                    ))
        self.subtotal_label.configure(text=f"Subtotal: Rs. {subtotal:,.2f}")

    def selected_id(self):
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("Selection", "Select a cart item first.", parent=self.app)
            return None
        return self.tree.item(selection[0], "values")[0]

    def add_item(self):
        try:
            self.store.manage_cart(self.customer_var.get(), "add",
                                   self.product_var.get(), self.quantity_var.get())
            self.app.success("Product added to cart.")
            self.load_cart()
        except (ValueError, KeyError, TypeError, PermissionError) as exc:
            self.app.error(exc)

    def update_item(self):
        product_id = self.selected_id()
        if not product_id:
            return
        try:
            self.store.manage_cart(self.customer_var.get(), "update",
                                   product_id, self.quantity_var.get())
            self.app.success("Cart quantity updated.")
            self.load_cart()
        except (ValueError, KeyError, TypeError, PermissionError) as exc:
            self.app.error(exc)

    def remove_item(self):
        product_id = self.selected_id()
        if not product_id:
            return
        try:
            self.store.manage_cart(self.customer_var.get(), "remove", product_id)
            self.app.success("Product removed from cart.")
            self.load_cart()
        except (ValueError, KeyError, TypeError, PermissionError) as exc:
            self.app.error(exc)

    def clear_cart(self):
        try:
            self.store.manage_cart(self.customer_var.get(), "clear")
            self.app.success("Cart cleared.")
            self.load_cart()
        except (ValueError, KeyError, TypeError, PermissionError) as exc:
            self.app.error(exc)


class CheckoutPage(BasePage):
    def refresh(self):
        for widget in self.winfo_children():
            widget.destroy()
        panel = self.panel()
        top = tk.Frame(panel, bg="white", padx=16, pady=12)
        top.pack(fill="x")
        tk.Label(top, text="Customer", bg="white", fg=COLORS["muted"]).pack(side="left")
        ids = list(self.store.customers.keys())
        self.customer_var = tk.StringVar(value=ids[0] if ids else "")
        customer_box = ttk.Combobox(top, textvariable=self.customer_var, values=ids,
                                    state="readonly", width=18)
        customer_box.pack(side="left", padx=8)
        customer_box.bind("<<ComboboxSelected>>", lambda event: self.load_summary())
        tk.Button(top, text="Refresh Summary", command=self.load_summary,
                  bg=COLORS["navy_light"], fg="white", relief="flat",
                  padx=12).pack(side="left")

        body = tk.Frame(panel, bg="white")
        body.pack(fill="both", expand=True, padx=16, pady=16)
        columns = (
            ("id", "Product ID"), ("name", "Product"), ("quantity", "Qty"),
            ("price", "Unit Price"), ("total", "Total"),
        )
        self.tree = self.app.make_tree(body, columns,
                                       {"id": 110, "name": 220, "quantity": 80,
                                        "price": 130, "total": 130})

        summary = tk.Frame(body, bg="white")
        summary.pack(fill="x", pady=12)
        self.summary_labels = {}
        for key, label in (
            ("subtotal", "Subtotal"), ("discount", "Discount"),
            ("delivery", "Delivery"), ("total", "Final Amount"),
        ):
            row = tk.Frame(summary, bg="white")
            row.pack(fill="x", pady=2)
            tk.Label(row, text=label, bg="white", fg=COLORS["muted"]).pack(side="left")
            value = tk.Label(row, text="Rs. 0.00", bg="white", fg=COLORS["text"],
                             font=("Segoe UI", 10, "bold"))
            value.pack(side="right")
            self.summary_labels[key] = value

        buttons = tk.Frame(body, bg="white")
        buttons.pack(fill="x", pady=8)
        tk.Button(buttons, text="Simulate Payment Failure", command=lambda: self.place_order(False),
                  bg="#FEF3F2", fg=COLORS["red"], relief="flat", padx=14).pack(side="right", padx=6)
        tk.Button(buttons, text="Simulate Payment Success", command=lambda: self.place_order(True),
                  bg=COLORS["green"], fg="white", relief="flat", padx=14).pack(side="right")
        self.load_summary()

    def load_summary(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        customer_id = self.customer_var.get()
        cart = self.store.carts.get(customer_id)
        subtotal = 0.0
        if cart:
            subtotal = cart.calculate_subtotal(self.store.products)
            for item in cart.cart_items:
                product = self.store.products.get(item["product_id"])
                if product:
                    self.tree.insert("", "end", values=(
                        product.product_id, product.name, item["quantity"],
                        f"Rs. {product.price:,.2f}",
                        f"Rs. {product.price * item['quantity']:,.2f}",
                    ))
        discount, delivery, total = self.store.calculate_charges(subtotal)
        self.summary_labels["subtotal"].configure(text=f"Rs. {subtotal:,.2f}")
        self.summary_labels["discount"].configure(text=f"Rs. {discount:,.2f}")
        self.summary_labels["delivery"].configure(text=f"Rs. {delivery:,.2f}")
        self.summary_labels["total"].configure(text=f"Rs. {total:,.2f}")

    def place_order(self, payment_succeeded):
        try:
            order = self.store.place_order(self.customer_var.get(), payment_succeeded)
            self.app.success(f"Order placed successfully: {order.order_id}")
            self.load_summary()
        except (ValueError, KeyError, TypeError, PermissionError) as exc:
            self.app.error(exc)


class OrdersPage(BasePage):
    def refresh(self):
        for widget in self.winfo_children():
            widget.destroy()
        panel = self.panel()
        toolbar = tk.Frame(panel, bg="white", height=58)
        toolbar.pack(fill="x", padx=12, pady=12)
        tk.Label(toolbar, text="Order ID", bg="white", fg=COLORS["muted"]).pack(side="left")
        self.search_var = tk.StringVar()
        entry = tk.Entry(toolbar, textvariable=self.search_var, width=24, relief="solid", bd=1)
        entry.pack(side="left", ipady=4, padx=8)
        entry.bind("<Return>", lambda event: self.search())
        tk.Button(toolbar, text="Search", command=self.search, bg=COLORS["navy_light"],
                  fg="white", relief="flat", padx=12).pack(side="left")

        tk.Label(toolbar, text="Status", bg="white", fg=COLORS["muted"]).pack(side="left", padx=(12, 0))
        self.status_var = tk.StringVar(value="Pending")
        ttk.Combobox(toolbar, textvariable=self.status_var,
                     values=list(Order.VALID_STATUSES), state="readonly", width=15).pack(
                         side="left", padx=8)
        tk.Button(toolbar, text="Update", command=self.update_status, bg=COLORS["blue"],
                  fg="white", relief="flat", padx=12).pack(side="left")
        tk.Button(toolbar, text="Cancel", command=self.cancel_order, bg="#FEF3F2",
                  fg=COLORS["red"], relief="flat", padx=12).pack(side="left", padx=6)
        tk.Button(toolbar, text="Details", command=self.show_details, bg=COLORS["background"],
                  fg=COLORS["text"], relief="flat", padx=12).pack(side="right")

        columns = (
            ("id", "Order ID"), ("customer", "Customer"), ("date", "Date"),
            ("status", "Status"), ("total", "Total"),
        )
        self.tree = self.app.make_tree(panel, columns,
                                       {"id": 180, "customer": 140, "date": 170,
                                        "status": 110, "total": 130})
        self.load_rows(list(self.store.orders.values()))

    def load_rows(self, orders):
        for row in self.tree.get_children():
            self.tree.delete(row)
        for order in orders:
            self.tree.insert("", "end", values=(order.order_id, order.customer_id,
                                                order.date, order.status,
                                                f"Rs. {order.total:,.2f}"))

    def search(self):
        term = self.search_var.get().strip()
        if not term:
            self.load_rows(list(self.store.orders.values()))
            return
        term_lower = term.lower()
        results = [
            order for order in self.store.orders.values()
            if term_lower in order.order_id.lower()
            or term_lower in order.customer_id.lower()
        ]
        self.load_rows(results)

    def selected_id(self):
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("Selection", "Select an order first.", parent=self.app)
            return None
        return self.tree.item(selection[0], "values")[0]

    def update_status(self):
        order_id = self.selected_id()
        if not order_id:
            return
        try:
            self.store.update_order_status(order_id, self.status_var.get())
            self.app.success("Order status updated.")
            self.refresh()
        except (ValueError, KeyError, PermissionError) as exc:
            self.app.error(exc)

    def cancel_order(self):
        order_id = self.selected_id()
        if not order_id:
            return
        if not messagebox.askyesno("Cancel Order", f"Cancel order {order_id}?",
                                   parent=self.app):
            return
        try:
            self.store.cancel_order(order_id)
            self.app.success("Order cancelled and eligible stock restored.")
            self.refresh()
        except (ValueError, KeyError, PermissionError) as exc:
            self.app.error(exc)

    def show_details(self):
        order_id = self.selected_id()
        if not order_id:
            return
        order = self.store.orders[order_id]
        text = (
            f"Order ID: {order.order_id}\n"
            f"Customer: {order.customer_id}\n"
            f"Date: {order.date}\n"
            f"Status: {order.status}\n"
            f"Total: Rs. {order.total:,.2f}\n\n"
        )
        text += "\n".join(
            f"{item['product_id']} | {item['name']} | Qty {item['quantity']} "
            f"| Rs. {item['unit_price']:,.2f}"
            for item in order.items
        )
        messagebox.showinfo("Order Details", text, parent=self.app)


class ReportsPage(BasePage):
    def refresh(self):
        for widget in self.winfo_children():
            widget.destroy()
        panel = self.panel()
        toolbar = tk.Frame(panel, bg="white", height=58)
        toolbar.pack(fill="x", padx=12, pady=12)
        tk.Button(toolbar, text="Export CSV Reports", command=self.export_reports,
                  bg=COLORS["blue"], fg="white", relief="flat", padx=14).pack(side="right")

        metrics = self.app.reports.get_metrics()
        cards = [
            ("Products", metrics["total_products"], COLORS["blue"]),
            ("Customers", metrics["registered_customers"], COLORS["orange"]),
            ("Orders", metrics["total_orders"], "#7F56D9"),
            ("Successful", metrics["successful_orders"], COLORS["green"]),
            ("Cancelled", metrics["cancelled_orders"], COLORS["red"]),
            ("Revenue", f"Rs. {metrics['total_revenue']:,.2f}", COLORS["green"]),
            ("Units Sold", metrics["units_sold"], COLORS["navy_light"]),
        ]
        cards_frame = tk.Frame(panel, bg="white")
        cards_frame.pack(fill="x", padx=12)
        for title, value, color in cards:
            card = tk.Frame(cards_frame, bg="white", highlightbackground=COLORS["border"],
                            highlightthickness=1)
            card.pack(side="left", fill="both", expand=True, padx=4, pady=4)
            tk.Frame(card, bg=color, height=4).pack(fill="x")
            tk.Label(card, text=title, bg="white", fg=COLORS["muted"],
                     font=("Segoe UI", 8, "bold")).pack(pady=(8, 2))
            tk.Label(card, text=str(value), bg="white", fg=COLORS["text"],
                     font=("Segoe UI", 10, "bold")).pack(pady=(0, 8))

        notebook = ttk.Notebook(panel)
        notebook.pack(fill="both", expand=True, padx=12, pady=12)

        best_tab = tk.Frame(notebook, bg="white")
        inventory_tab = tk.Frame(notebook, bg="white")
        low_tab = tk.Frame(notebook, bg="white")
        notebook.add(best_tab, text="Best-Selling")
        notebook.add(inventory_tab, text="Inventory")
        notebook.add(low_tab, text="Stock Alerts")

        best_tree = self.app.make_tree(
            best_tab,
            (("id", "Product ID"), ("name", "Product"), ("units", "Units Sold")),
            {"id": 140, "name": 260, "units": 120},
        )
        for product_id, quantity in metrics["best_sellers"]:
            product = self.store.products.get(product_id)
            name = product.name if product else "Deleted Product"
            best_tree.insert("", "end", values=(product_id, name, quantity))

        inventory_tree = self.app.make_tree(
            inventory_tab,
            (("id", "Product ID"), ("name", "Name"), ("category", "Category"),
             ("price", "Price"), ("stock", "Stock")),
            {"id": 110, "name": 220, "category": 160, "price": 120, "stock": 100},
        )
        for product in self.store.products.values():
            inventory_tree.insert("", "end", values=(
                product.product_id, product.name, product.category,
                f"Rs. {product.price:,.2f}", product.stock_quantity,
            ))

        alert_tree = self.app.make_tree(
            low_tab,
            (("id", "Product ID"), ("name", "Name"), ("stock", "Stock"), ("alert", "Status")),
            {"id": 110, "name": 220, "stock": 100, "alert": 140},
        )
        for product in self.store.products.values():
            if product.stock_quantity == 0:
                alert_tree.insert("", "end", values=(product.product_id, product.name,
                                                     product.stock_quantity, "Out of Stock"))
            elif product.stock_quantity <= 10:
                alert_tree.insert("", "end", values=(product.product_id, product.name,
                                                     product.stock_quantity, "Low Stock"))

    def export_reports(self):
        try:
            self.app.reports.export_reports()
            folder = filedialog.askdirectory(
                title="CSV Reports Already Exported; Open Report Folder",
                initialdir=str(self.store.reports_dir),
                parent=self.app,
            )
            self.app.success(
                "CSV reports exported to:\n"
                f"{self.store.reports_dir}"
            )
        except (PermissionError, OSError) as exc:
            self.app.error(exc)


if __name__ == "__main__":
    app = ShoppingApp()
    app.mainloop()

    def edit_customer(self):
        customer_id = self.selected_id()
        if not customer_id:
            return
        customer = self.store.customers[customer_id]
        dialog = EntryDialog(self.app, "Edit Customer",
                             [("Full Name", "name"), ("Phone", "phone"), ("Address", "address")],
                             {"name": customer.name, "phone": customer.phone, "address": customer.address})
        if dialog.result:
            try:
                data = dialog.result
                customer.update_customer_details(data["name"], data["phone"], data["address"])
                self.store.save_all()
                self.app.success("Customer updated successfully.")
                self.refresh()
            except (ValueError, KeyError, TypeError, PermissionError) as exc:
                self.app.error(exc)

