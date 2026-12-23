"""Summarize one axis of an offline motion trial, optionally compare matched trials."""
import argparse
import csv
import json
import math
from decimal import Decimal, InvalidOperation


def read_trial(path):
    rows = []
    with open(path, encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f, strict=True)
        if next(reader, []) != ["t_ms", "target", "actual"]:
            raise ValueError("expected t_ms,target,actual")
        for i, row in enumerate(reader, 2):
            if len(row) != 3:
                raise ValueError("line {} needs three fields".format(i))
            t, target, actual = map(float, row)
            err = actual - target
            if not all(map(math.isfinite, (t, target, actual, err))):
                raise ValueError("nonfinite value on line {}".format(i))
            if t < 0 or (rows and t <= rows[-1][0]):
                raise ValueError("invalid time on line {}".format(i))
            rows.append((t, target, err, Decimal(row[1]), Decimal(row[2])))
    if len(rows) < 2:
        raise ValueError("need at least two samples")
    return rows


def performance(rows, metric, zero_band):
    selected = rows[-1:] if metric == "endpoint" else rows
    total = deviation = Decimal(0)
    excluded = 0
    for row in selected:
        target, actual = row[3:]
        if abs(target) <= zero_band:
            excluded += 1
            continue
        total += abs(target)
        deviation += abs(actual - target)
    result = dict(metric=metric, tolerance_pct=30, excluded=excluded,
                  evaluated=len(selected) - excluded)
    if not total:
        return dict(result, status="absolute_required", error_pct=None)
    # Compare in decimal units before rounding, including the exact boundary.
    status = "normal" if deviation * 10 <= total * 3 else "outside_tolerance"
    return dict(result, status=status, error_pct=float(100 * deviation / total))


def summarize(rows, metric, zero_band):
    peak = max(rows, key=lambda r: abs(r[2]))
    return dict(performance=performance(rows, metric, zero_band),
                samples=len(rows), start_ms=rows[0][0], end_ms=rows[-1][0],
                max_gap_ms=max(rows[i][0] - rows[i-1][0] for i in range(1, len(rows))),
                mae=math.fsum(abs(r[2]) for r in rows) / len(rows),
                peak_abs=abs(peak[2]), peak_ms=peak[0], last_signed=rows[-1][2])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before")
    parser.add_argument("after", nargs="?")
    parser.add_argument("--metric", choices=("tracking", "endpoint"), default="tracking",
                        help="score the selected window or only the final measurement")
    parser.add_argument("--zero-band", default="0", help="exclude absolute targets at or below this value")
    args = parser.parse_args()
    try:
        band = Decimal(args.zero_band)
        if not band.is_finite() or band < 0:
            parser.error("zero-band must be finite and nonnegative")
        a = read_trial(args.before)
        result = {"before": summarize(a, args.metric, band)}
        if args.after:
            b = read_trial(args.after)
            if len(a) != len(b) or any((x[0], x[3]) != (y[0], y[3]) for x, y in zip(a, b)):
                raise ValueError("different times or targets, analyze separately")
            result["after"] = summarize(b, args.metric, band)
            result["after_minus_before"] = {
                key: result["after"][key] - result["before"][key]
                for key in ("mae", "peak_abs", "last_signed")}
        print(json.dumps(result, indent=2, allow_nan=False))
    except (OSError, csv.Error, InvalidOperation, ValueError, OverflowError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
