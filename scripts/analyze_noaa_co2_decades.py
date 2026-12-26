"""Recompute a fixed descriptive contrast of NOAA published annual and monthly means."""
import argparse
import csv
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/noaa-co2"
PINS = {
    "co2_annmean_gl.csv": "7b40c6d4f208baa44259e6baafaaa3f878c6e51db3dd77b08055379f35ad0d7c",
    "co2_mm_gl.csv": "d6621deed45dd49827e479b3b243ec7f13fb3f8ae2caec8d428a65cb5fdf150b",
}
DECADES = (range(1980, 1990), range(2010, 2020))


def read_series(path, name, columns, key_columns, value_column):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != PINS[name]:
        raise ValueError(f"{name}: source SHA-256 mismatch")
    rows = csv.DictReader(line for line in raw.decode("utf-8").splitlines()
                          if line and not line.startswith("#"))
    if rows.fieldnames != columns:
        raise ValueError("unexpected source header")
    output = {}
    for row in rows:
        key = tuple(int(row[k]) for k in key_columns)
        if key in output or not re.fullmatch(r"[0-9]+\.[0-9]{2}", row[value_column]):
            raise ValueError("duplicate key or unexpected decimal")
        output[key] = Fraction(Decimal(row[value_column]))
    return output


def mean(values):
    return sum(values, Fraction()) / len(values)


def terminating(value):
    decimal = Decimal(value.numerator) / Decimal(value.denominator)
    if Fraction(decimal) != value:
        raise ValueError("expected terminating decimal")
    return str(decimal)


def calculate(annual_path, monthly_path):
    a = read_series(annual_path, "co2_annmean_gl.csv", ["year", "mean", "unc"], ["year"], "mean")
    m = read_series(monthly_path, "co2_mm_gl.csv",
                    ["year", "month", "decimal", "average", "average_unc", "trend", "trend_unc"],
                    ["year", "month"], "average")
    annual_means, monthly_means, details = [], [], []
    for period in DECADES:
        year_keys = {(y,) for y in period}
        month_keys = {(y, month) for y in period for month in range(1, 13)}
        if not year_keys <= a.keys() or month_keys != {key for key in m if key[0] in period}:
            raise ValueError("incomplete or unexpected decade coverage")
        annual_means.append(mean([a[key] for key in sorted(year_keys)]))
        monthly_means.append(mean([m[key] for key in sorted(month_keys)]))
        for y in period:
            monthly = mean([m[(y, month)] for month in range(1, 13)])
            details.append({"year": y, "published_annual_ppm": terminating(a[(y,)]),
                            "equal_weight_monthly_mean_ppm_fraction": str(monthly),
                            "annual_minus_monthly_ppm_fraction": str(a[(y,)] - monthly)})
    max_disagreement = max(abs(Fraction(row["annual_minus_monthly_ppm_fraction"])) for row in details)
    return {
        "format": "LIBRARY-NOAA-CO2-DECADE-CONTRAST/0.1",
        "source_sha256": PINS,
        "source_file_creation_date": "2026-12-16",
        "periods": ["1980-1989", "2010-2019"],
        "annual": {"years_per_decade": 10, "means_ppm": list(map(terminating, annual_means)),
                   "difference_ppm": terminating(annual_means[1] - annual_means[0])},
        "monthly": {"months_per_decade": 120, "means_ppm_fraction": list(map(str, monthly_means)),
                    "difference_ppm": terminating(monthly_means[1] - monthly_means[0]),
                    "maximum_annual_disagreement_ppm_fraction": str(max_disagreement),
                    "annual_comparisons": details},
        "raw_measurement_replication": False,
        "causal_inference": False,
        "source_license": "CC0-1.0",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--annual", type=Path, default=DATA / "co2_annmean_gl.csv")
    parser.add_argument("--monthly", type=Path, default=DATA / "co2_mm_gl.csv")
    args = parser.parse_args()
    try:
        print(json.dumps(calculate(args.annual, args.monthly), indent=2, sort_keys=True))
    except (OSError, ValueError, KeyError) as exc:
        parser.exit(2, f"NOAA analysis rejected: {exc}\n")
