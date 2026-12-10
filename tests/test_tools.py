import unittest
from pathlib import Path
from src.tools import web_search, fetch_web_content, save_report_to_file
from src.config import Config

class TestResearchTools(unittest.TestCase):

    def test_web_search(self):
        """Test web search returns non-empty result list or formatted structure."""
        results = web_search("AI technology 2026", max_results=3)
        self.assertIsInstance(results, list)
        if len(results) > 0:
            first = results[0]
            self.assertIn("title", first)
            self.assertIn("url", first)
            self.assertIn("snippet", first)

    def test_fetch_web_content(self):
        """Test fetching content from a sample web page."""
        content = fetch_web_content("https://httpbin.org/html")
        self.assertIsInstance(content, str)
        self.assertIn("Herman Melville", content)

    def test_save_report_to_file(self):
        """Test saving markdown report to file."""
        test_filename = "test_unit_report.md"
        test_content = "# Test Report\n\n## 1. Executive Summary\n- Unit test pass."
        
        success = save_report_to_file(test_filename, test_content)
        self.assertTrue(success)
        
        filepath = Config.REPORTS_DIR / test_filename
        self.assertTrue(filepath.exists())
        
        with open(filepath, "r", encoding="utf-8") as f:
            read_data = f.read()
        self.assertEqual(read_data, test_content)
        
        # Cleanup
        if filepath.exists():
            filepath.unlink()

if __name__ == "__main__":
    unittest.main()
