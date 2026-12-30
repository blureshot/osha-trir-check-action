import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class Tests(unittest.TestCase):
    def run_file(self, data, expected, ext="csv", options=()):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / ("sample input." + ext)
            path.write_text(data, encoding="utf8")
            out = Path(tmp) / "outputs"
            result = subprocess.run(
                [sys.executable, str(ROOT / "check.py"), *options, str(path)],
                capture_output=True,
                text=True,
                env={**os.environ, "GITHUB_OUTPUT": str(out)},
            )
            self.assertEqual(
                result.returncode, int(bool(expected)), result.stdout + result.stderr
            )
            if data == (ROOT / "tests/sample.csv").read_text():
                self.assertIn("TRIR=8.00 DART=6.00 LTIR=2.00", result.stdout)
            self.assertEqual(out.read_text().strip(), f"errors={expected}")

    def test_valid(self):
        self.run_file((ROOT / "tests/sample.csv").read_text(), 0)

    def test_empty(self):
        self.run_file("", 1)

    def test_hours(self):
        self.run_file("hours,G,H,I,J,total\n0,0,0,0,0,0", 1)

    def test_negative(self):
        self.run_file("hours,G,H,I,J,total\n100,-1,0,0,0,0", 1)

    def test_total(self):
        self.run_file("hours,G,H,I,J,total\n500,0,0,0,0,2", 1)

    def test_fatal(self):
        self.run_file("hours,G,H,I,J,total\n200000,1,0,0,0,1", 0)
