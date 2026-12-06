import csv
import io
import subprocess
import sys
import unittest
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory

from review import read_report, write_comparison

ROOT = Path(__file__).resolve().parent


class ReviewTests(unittest.TestCase):
    def test_cli_compares_units_and_signs_and_preserves_provenance(self):
        result = subprocess.run(
            [sys.executable, "-B", "review.py", "examples/report-a.csv", "examples/report-b.csv"],
            cwd=ROOT, check=True, capture_output=True, text=True,
        )
        rows = {row["member"]: row for row in csv.DictReader(io.StringIO(result.stdout))}
        matched = rows["DEMO-B01"]
        self.assertEqual(matched["status"], "AGREES")
        self.assertEqual(matched["a_source"], "report-a.csv:2")
        self.assertEqual(matched["b_source"], "report-b.csv:3")
        self.assertEqual(Decimal(matched["difference_kn"]), 0)
        self.assertEqual(rows["DEMO-B02"]["status"], "REVIEW")
        self.assertEqual(Decimal(rows["DEMO-B02"]["difference_kn"]), 8)
        self.assertEqual(rows["DEMO-B03"]["status"], "MISSING_B")
        self.assertEqual(rows["DEMO-B04"]["status"], "MISSING_A")

    def test_rejects_ambiguous_inputs_with_source_location(self):
        header = "member,load_case,axial_force,unit,sign_convention\n"
        valid_row = "B1,SLS,120,kN,compression_positive\n"
        cases = (
            ("\n" + valid_row + valid_row, "fixture.csv:4: duplicate member and load case"),
            ("B1,SLS,120,kn,compression_positive\n", "fixture.csv:2: unsupported force unit"),
            ("B1,SLS,120,kN,\n", "fixture.csv:2: missing required value"),
            ("B1,SLS,NaN,kN,compression_positive\n", "fixture.csv:2: expected a finite force"),
        )
        with TemporaryDirectory() as directory:
            fixture = Path(directory) / "fixture.csv"
            for rows, message in cases:
                with self.subTest(rows=rows):
                    fixture.write_text(header + rows, encoding="utf-8")
                    with self.assertRaises(ValueError) as error:
                        read_report(fixture)
                    self.assertIn(message, str(error.exception))

    def test_tolerance_boundary_is_inclusive(self):
        output = io.StringIO()
        left = read_report(ROOT / "examples/report-a.csv")
        right = read_report(ROOT / "examples/report-b.csv")
        write_comparison(left, right, output, Decimal("8"))
        rows = list(csv.DictReader(io.StringIO(output.getvalue())))
        self.assertEqual(rows[1]["status"], "AGREES")


if __name__ == "__main__":
    unittest.main()
