import importlib.util
import unittest
from pathlib import Path


class GuiIntegrationTests(unittest.TestCase):
    def test_app_module_exists_and_importable(self):
        app_path = Path(__file__).resolve().parents[1] / "app.py"
        self.assertTrue(app_path.exists())
        spec = importlib.util.spec_from_file_location("shopping_app", app_path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        self.assertTrue(hasattr(module, "ShoppingApp"))
        self.assertTrue(hasattr(module, "DashboardPage"))

    def test_gui_integration_mapping_exists(self):
        mapping_path = Path(__file__).resolve().parents[1] / "BACKEND_INTEGRATION_MAPPING.md"
        self.assertTrue(mapping_path.exists())
        content = mapping_path.read_text(encoding="utf-8")
        self.assertIn("Store.manage_cart()", content)
        self.assertIn("ReportService.export_reports()", content)

    def test_single_launcher_exists(self):
        project_dir = Path(__file__).resolve().parents[1]
        launcher = project_dir / "run_all.py"
        batch_launcher = project_dir / "run_app.bat"
        self.assertTrue(launcher.exists())
        self.assertTrue(batch_launcher.exists())
        content = launcher.read_text(encoding="utf-8")
        self.assertIn("main.py", content)
        self.assertIn("app.py", content)


if __name__ == "__main__":
    unittest.main()
