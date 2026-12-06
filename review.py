"""Compare axial-force report extracts. Use --help for the CSV interface."""

import argparse
import csv
import sys
from decimal import Decimal, InvalidOperation, localcontext
from pathlib import Path

FACTORS = {"N": Decimal("0.001"), "kN": Decimal("1"), "MN": Decimal("1000")}
SIGNS = {"compression_positive": 1, "tension_positive": -1}
FIELDS = ("member", "load_case", "axial_force", "unit", "sign_convention")


def compression_positive(value: float, *, compression_is_positive: bool) -> float:
    return value if compression_is_positive else -value


def compare_reports(left_kn: float, right_kn: float) -> tuple[float, bool]:
    difference = abs(Decimal(str(left_kn)) + Decimal(str(right_kn)))
    return float(difference), difference <= Decimal("0.01")


def read_report(path: Path) -> dict:
    records = {}
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream, strict=True)
        if (not reader.fieldnames or len(set(reader.fieldnames)) != len(reader.fieldnames)
                or not set(FIELDS).issubset(reader.fieldnames)):
            raise ValueError(f"{path}: expected columns {', '.join(FIELDS)}")
        while True:
            source = f"{path.name}:{reader.line_num + 1}"
            row = next(reader, None)
            if row is None:
                break
            if None in row or any(not (row[key] or "").strip() for key in FIELDS):
                raise ValueError(f"{source}: missing required value or extra column")
            member, case, axial_force, unit, sign = (row[key].strip() for key in FIELDS)
            key = (member, case)
            if key in records:
                raise ValueError(f"{source}: duplicate member and load case {key}")
            if unit not in FACTORS or sign not in SIGNS:
                raise ValueError(f"{source}: unsupported force unit or sign convention")
            try:
                value = Decimal(axial_force)
            except InvalidOperation as error:
                raise ValueError(f"{source}: invalid axial force") from error
            if not value.is_finite() or not -15 <= value.adjusted() <= 15 or len(value.as_tuple().digits) > 16:
                raise ValueError(f"{source}: expected a finite force within the demo's numeric range")
            normalized = value * FACTORS[unit] * SIGNS[sign]
            records[key] = (source, axial_force, unit, sign, normalized)
    return records


def write_comparison(left: dict, right: dict, output, tolerance: Decimal) -> None:
    writer = csv.writer(output, lineterminator="\n")
    report_fields = ("source", "reported_force", "unit", "sign_convention", "compression_positive_kn")
    writer.writerow([
        "member", "load_case",
        *(f"{side}_{field}" for side in ("a", "b") for field in report_fields),
        "difference_kn", "status",
    ])
    for key in sorted(left.keys() | right.keys()):
        a, b = left.get(key), right.get(key)
        if a is None or b is None:
            difference, status = "", "MISSING_A" if a is None else "MISSING_B"
        else:
            with localcontext() as context:
                context.prec = 64
                difference = abs(a[-1] - b[-1])
            status = "AGREES" if difference <= tolerance else "REVIEW"
        writer.writerow([*key, *(a or ("",) * 5), *(b or ("",) * 5), difference, status])


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reports", type=Path, nargs="*", metavar="REPORT")
    parser.add_argument("--tolerance-kn", type=Decimal, default=Decimal("0.01"))
    args = parser.parse_args()
    if len(args.reports) not in (0, 2):
        parser.error("provide two report paths, or omit both to run the bundled sample")
    if not args.tolerance_kn.is_finite() or args.tolerance_kn < 0:
        parser.error("--tolerance-kn must be finite and nonnegative")
    sample_dir = Path(__file__).parent / "examples"
    first, second = args.reports or (sample_dir / "report-a.csv", sample_dir / "report-b.csv")
    try:
        left, right = read_report(first), read_report(second)
        write_comparison(left, right, sys.stdout, args.tolerance_kn)
    except (OSError, ValueError, csv.Error) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
