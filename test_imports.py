import unittest

class ImportTests(unittest.TestCase):
    def test_package_imports(self):
        import cfc
        from cfc.controller import ScanController
        from cfc.gui import FileCleanerApp
        self.assertTrue(callable(cfc.gui_main))
        self.assertTrue(ScanController())
        # Avoid launching full GUI; just ensure class exists
        self.assertTrue(FileCleanerApp)

if __name__ == '__main__':
    unittest.main()
