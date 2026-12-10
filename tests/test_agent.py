import unittest
from src.agent.react_engine import ReActEngine
from src.llm.provider import LLMClient
from src.config import Config

class TestReActEngine(unittest.TestCase):

    def setUp(self):
        self.engine = ReActEngine(llm_client=LLMClient(provider="mock"), max_iterations=3)

    def test_parse_action_web_search(self):
        text = 'Thought: Cần tìm kiếm thêm.\nAction: web_search(query="xu hướng công nghệ 2026")'
        tool_name, args = self.engine._parse_action(text)
        self.assertEqual(tool_name, "web_search")
        self.assertEqual(args.get("query"), "xu hướng công nghệ 2026")

    def test_parse_action_fetch_web_content(self):
        text = 'Thought: Đọc nội dung bài viết.\nAction: fetch_web_content(url="https://example.com/article")'
        tool_name, args = self.engine._parse_action(text)
        self.assertEqual(tool_name, "fetch_web_content")
        self.assertEqual(args.get("url"), "https://example.com/article")

    def test_parse_action_save_report(self):
        text = 'Thought: Đã đủ thông tin.\nAction: save_report_to_file(filename="test_report.md", content="# Báo cáo mẫu")'
        tool_name, args = self.engine._parse_action(text)
        self.assertEqual(tool_name, "save_report_to_file")
        self.assertEqual(args.get("filename"), "test_report.md")
        self.assertIn("Báo cáo mẫu", args.get("content"))

    def test_agent_mock_run(self):
        result = self.engine.run("Nghiên cứu thị trường AI")
        self.assertTrue(result["success"])
        self.assertGreater(result["total_steps"], 0)
        
        # Cleanup mock generated report
        report_file = Config.REPORTS_DIR / result["report_filename"]
        if report_file.exists():
            report_file.unlink()

if __name__ == "__main__":
    unittest.main()
