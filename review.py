"""Compare two synthetic structural report extracts in a common sign convention."""

from math import isclose


def compression_positive(value: float, *, compression_is_positive: bool) -> float:
    return value if compression_is_positive else -value


def compare_reports(left_kn: float, right_kn: float) -> tuple[float, bool]:
    normalized_right = compression_positive(right_kn, compression_is_positive=False)
    difference = abs(left_kn - normalized_right)
    return difference, isclose(left_kn, normalized_right, rel_tol=0, abs_tol=0.01)


def main() -> None:
    example_rows = (
        ("DEMO-B01", "SLS-01", 120.0, -120.0),
        ("DEMO-B02", "SLS-01", 108.0, -100.0),
    )
    for member, load_case, report_a, report_b in example_rows:
        difference, agrees = compare_reports(report_a, report_b)
        status = "AGREES" if agrees else "REVIEW"
        print(
            f"{member} {load_case} | Report A: {report_a:g} kN | "
            f"Report B: {report_b:g} kN | Difference: {difference:g} kN | {status}"
        )


if __name__ == "__main__":
    main()
