#!/usr/bin/env python3
"""Tests for check_catalog.py. Run: python3 scripts/test_check_catalog.py"""

import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent / "check_catalog.py"
REPO = SCRIPT.parent.parent


def run(*args, cwd):
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        cwd=cwd,
        capture_output=True,
        text=True,
    )


class CheckCatalogTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)
        self.copy = self.tmp / "repo"
        self.copy.mkdir()
        shutil.copy(REPO / "README.md", self.copy / "README.md")
        shutil.copytree(REPO / "lists", self.copy / "lists")

    def check_copy(self):
        return run("--root", str(self.copy), cwd=self.tmp)

    def test_repo_passes_from_other_directory(self):
        result = run(cwd=self.tmp)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("Total: 54 templates in 9 category files", result.stdout)

    def test_unindexed_category_file(self):
        (self.copy / "lists" / "extra.md").write_text("# Extra\n\n- Extra List\n")
        result = self.check_copy()
        self.assertEqual(result.returncode, 1)
        self.assertIn("unindexed category file: lists/extra.md", result.stdout)

    def test_missing_link_target(self):
        (self.copy / "lists" / "safety.md").unlink()
        result = self.check_copy()
        self.assertEqual(result.returncode, 1)
        self.assertIn("missing link target: README links lists/safety.md", result.stdout)

    def test_template_total_mismatch(self):
        with open(self.copy / "lists" / "finance.md", "a") as f:
            f.write("- Extra Finance List\n")
        result = self.check_copy()
        self.assertEqual(result.returncode, 1)
        self.assertIn("template total 55 != expected 54", result.stdout)
        self.assertIn("README claims 54 list templates, counted 55", result.stdout)


if __name__ == "__main__":
    unittest.main()
