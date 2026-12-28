"""Synthetic regression tests for read-only live script preflight."""
import json
import pathlib
import subprocess
import sys
import tempfile
import unittest

SCRIPT = pathlib.Path(__file__).with_name("check_structure.py")

def inspect(text):
    with tempfile.TemporaryDirectory() as directory:
        path = pathlib.Path(directory) / "sample.txt"
        path.write_text(text, encoding="utf-8")
        output = subprocess.check_output(
            [sys.executable, "-B", str(SCRIPT), str(path), "--json"], text=True
        )
        return json.loads(output)

class StructureRegression(unittest.TestCase):
    def test_normal_structure(self):
        r = inspect("论点：优化报告交付\n分论点：流程更清晰｜方便复核")
        self.assertEqual((r["论点数"], r["分论点组数"]), (1, 1))
        self.assertFalse(r["医疗绝对表述命中"])
    def test_negative_context_does_not_hide_other_risks(self):
        r = inspect("不能承诺根治，但加微信就能100%治愈。")
        self.assertIn("100%", [x["word"] for x in r["绝对化命中"]])
        self.assertIn("加微信", [x["word"] for x in r["导流敏感命中"]])
        self.assertIn("治愈", [x["word"] for x in r["医疗绝对表述命中"]])
        self.assertTrue(all(x["含否定提示"] for x in r["医疗绝对表述命中"]))
    def test_negated_word_is_review_candidate(self):
        r = inspect("不能承诺治愈。")
        self.assertTrue(r["医疗绝对表述命中"][0]["含否定提示"])
    def test_double_dash_is_one_punctuation(self):
        self.assertEqual(inspect("这一步——需要人工复核。")["破折号"], 1)
    def test_empty_input(self):
        r = inspect("")
        self.assertEqual(r["字数"],0)
        self.assertEqual(r["破折号密度"],0)

if __name__ == "__main__":
    unittest.main()
