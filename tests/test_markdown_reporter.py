import os
import sys
import tempfile
import types
import unittest
from datetime import datetime, timedelta, timezone


class _DummyTranslation:
    def __init__(self, text):
        self.text = text


class _DummyTranslator:
    async def translate(self, text, dest="zh-cn"):
        return _DummyTranslation(text)


# Provide lightweight googletrans stub when not installed in test environment
if "googletrans" not in sys.modules:
    googletrans_stub = types.ModuleType("googletrans")
    googletrans_stub.Translator = _DummyTranslator
    sys.modules["googletrans"] = googletrans_stub

from reporter.markdown_reporter import MarkdownReporter


class TestMarkdownReporterDateDirs(unittest.TestCase):
    def test_generate_writes_files_into_yyyy_mm_dd_directory(self):
        items = [
            {
                "title": "Sample 0day Advisory",
                "link": "https://example.com/advisory/1",
                "source": "HackerNews",
                "date": "2026-05-07 10:00:00",
                "summary": "Details of the advisory.",
                "type": "vulnerability",
            }
        ]

        orig_cwd = os.getcwd()
        with tempfile.TemporaryDirectory() as tmpdir:
            os.chdir(tmpdir)
            try:
                os.makedirs("result", exist_ok=True)
                reporter = MarkdownReporter(items)
                reporter.now = datetime(2026, 5, 7, 17, 30, tzinfo=timezone(timedelta(hours=8)))
                json_file, md_file = reporter.generate()

                expected_dir = os.path.join("result", "2026", "05", "07")
                expected_json = os.path.join(expected_dir, "0day_results_20260507_1730.json")
                expected_md = os.path.join(expected_dir, "0day_report_20260507_1730.md")
                expected_en_md = os.path.join(expected_dir, "0day_report_20260507_1730_en.md")

                self.assertEqual(json_file, expected_json)
                self.assertEqual(md_file, expected_md)
                self.assertTrue(os.path.isfile(expected_json))
                self.assertTrue(os.path.isfile(expected_md))
                self.assertTrue(os.path.isfile(expected_en_md))
            finally:
                os.chdir(orig_cwd)


    def test_generate_creates_missing_result_and_date_directories(self):
        items = [
            {
                "title": "Another Advisory",
                "link": "https://example.com/advisory/2",
                "source": "HackerNews",
                "date": "2026-12-01 09:00:00",
                "summary": "Summary text.",
            }
        ]

        orig_cwd = os.getcwd()
        with tempfile.TemporaryDirectory() as tmpdir:
            os.chdir(tmpdir)
            try:
                reporter = MarkdownReporter(items)
                reporter.now = datetime(2026, 12, 1, 9, 5, tzinfo=timezone(timedelta(hours=8)))
                json_file, md_file = reporter.generate()

                expected_dir = os.path.join("result", "2026", "12", "01")
                self.assertEqual(json_file, os.path.join(expected_dir, "0day_results_20261201_0905.json"))
                self.assertEqual(md_file, os.path.join(expected_dir, "0day_report_20261201_0905.md"))
                self.assertTrue(os.path.isfile(json_file))
                self.assertTrue(os.path.isfile(md_file))
            finally:
                os.chdir(orig_cwd)


if __name__ == "__main__":
    unittest.main()
