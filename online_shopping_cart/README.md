# Online Shopping Cart and Order Management System

A complete Python command-line shopping system built with object-oriented programming and standard-library JSON/CSV persistence.

## Features

- Product CRUD and stock management
- Customer registration and updates
- Case-insensitive product search
- Persistent customer carts
- Checkout with payment simulation
- Unique orders and status management
- Cancellation with eligible stock restoration
- Sales, inventory, and customer reports
- CSV exports
- Isolated `unittest` test data

## Project structure

See the `online_shopping_cart/` folder. Source code is separated into `models`, `services`, `utils`, `data`, `reports`, and `tests`.

## Requirements

- Python 3.10 or newer
- VS Code terminal or a standard terminal
- No external packages

## Setup and run

1. Install Python from https://www.python.org/downloads/
2. Open `online_shopping_cart` in VS Code.
3. Run:
   ```bash
   python main.py
   ```

### Run the desktop GUI

From the project folder:

```bash
python app.py
```

The GUI and CLI use the same `Store` instance logic and the same `data/*.json` files. Start the GUI from VS Code's terminal or a standard terminal.

The desktop interface uses a retail-style MYSHOP design inspired by modern fashion marketplaces:

- White marketplace header and category navigation
- Pink promotional hero banner
- Search-by-name, category, or product ID
- Product cards with stock status and Add to Bag actions
- Dashboard metrics and live inventory alerts

### Run frontend and backend together

The project uses Tkinter, not Streamlit. To start both the Tkinter GUI and the terminal CLI in one command:

```powershell
python run_all.py
```

On Windows, the CLI opens in a separate terminal window and the GUI opens as a desktop window. Closing the GUI also closes the launched CLI process.

## Tests

From the project folder:

```bash
python -m unittest discover -s tests -v
```

Tests use temporary directories and never modify the demonstration JSON files.

## Sample starting data

- Customer `C001`: Aarav Sharma
- Customer `C002`: Meera Patel
- Products include `P001` through `P005`

## Business rules

- Prices and stock quantities must be valid; stock cannot be negative.
- Cart quantities must be positive and cannot exceed current stock.
- Checkout validates every cart item before changing inventory.
- Inventory changes only after a successful payment simulation.
- A 10% discount applies when subtotal reaches Rs. 5000.
- Delivery is Rs. 150 below Rs. 5000 and free at Rs. 5000 or above.
- Cancelled and delivered/dispatched orders cannot be cancelled repeatedly.
- Cancelled orders restore stock once and remain in history.
- Cancelled orders are excluded from revenue and units sold.

## Class overview

- `Product`: catalogue data and price/stock operations
- `Customer`: customer identity and validated details
- `Cart`: cart items, quantities, removal, clearing, and subtotal
- `Order`: order items, final total, date/time, status, and cancellation
- `Store`: coordinates products, customers, carts, orders, persistence, and checkout

## Module overview

- `models/`: domain classes
- `services/`: presentation/report helpers and report calculations
- `utils/file_handler.py`: reusable JSON and CSV input/output
- `utils/validators.py`: input validation
- `utils/helpers.py`: menu choice helpers
- `main.py`: terminal menu application
- `config.py`: discount and delivery configuration

## OOP concepts

The project uses classes, constructors, instance methods, and encapsulation through private state conventions and controlled update methods. Inheritance is not needed because the domain entities do not share a behavior hierarchy. Polymorphism is unnecessary for this beginner-friendly console design.

## Data persistence

The application reads and writes UTF-8 JSON in `data/`. Atomic temporary-file replacement prevents partial overwrites for JSON saves. Missing JSON files are created automatically.

## Payment simulation

Choose success or failure from the checkout menu. The simulation never requests real payment credentials or stores card data.

## Sample terminal flow

```
ONLINE SHOPPING CART AND ORDER MANAGEMENT SYSTEM
1. Product Management
4. Shopping Cart
5. Place Order / Checkout
8. Exit
```

## Known limitations

- The application is a single-user terminal system.
- Payment is simulated rather than connected to a payment provider.
- Authentication is not part of this assignment.
