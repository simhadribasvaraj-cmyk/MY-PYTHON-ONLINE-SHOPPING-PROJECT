# Project Requirements Checklist

| Requirement | Implementation | Verification |
|---|---|---|
| Python 3 and standard library | `main.py`, all modules | Run `python main.py` |
| OOP/classes | `models/*.py` | Unit tests |
| Lists, tuples, sets, dictionaries | Models, store, menu code | Source inspection |
| JSON persistence | `utils/file_handler.py`, `models/store.py` | Test 13 |
| CSV export | `services/report_service.py` | Export menu and reports folder |
| Product class and CRUD | `models/product.py`, `models/store.py`, product menu | Tests 1, 2 |
| Customer class and validation | `models/customer.py`, customer menu | Tests 3, 4 |
| Cart class and operations | `models/cart.py`, cart menu | Tests 5, 6, 7 |
| Order class and statuses | `models/order.py`, order menu | Tests 11, 12 |
| Store orchestration | `models/store.py` | All tests |
| Main menu loop | `main.py` | Startup/exit verification |
| Product management submenu | `main.py` product menu | Manual/menu verification |
| Customer management submenu | `main.py` customer menu | Manual/menu verification |
| Browse/search | `main.py` browse menu | Manual verification |
| Shopping cart | `main.py` cart menu | Tests 5-7 |
| Checkout and charge calculation | `main.py`, `models/store.py`, `config.py` | Tests 8-10 |
| Atomic stock/checkout validation | `models/store.py.place_order()` | Tests 8-10 |
| Payment success/failure | Checkout menu and `place_order()` | Tests 9, 10 |
| Order management | `main.py` order menu | Tests 11, 12 |
| Reports and analytics | `services/report_service.py` | Tests 15, 16 |
| CSV report exports | `ReportService.export_reports()` | Export command |
| Persistent data files | `data/*.json` | Test 13 |
| Invalid input/exception handling | `utils/validators.py`, `main.py` | Manual invalid inputs |
| At least 10 test cases | `tests/test_project.py` | 16 unittest cases |
| README | `README.md` | Documentation review |
| Requirements file | `requirements.txt` | Standard-library-only note |

