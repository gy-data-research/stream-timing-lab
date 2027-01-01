"""Compare two event feeds using timestamps from a shared monotonic clock."""
import argparse
import csv
from statistics import median, quantiles


def compare(rows):
    first = {"A": {}, "B": {}}
    duplicates = 0
    for row in rows:
        source, key = row["source"], row["event_id"].strip()
        stamp = int(row["received_ns"])
        if source not in first or not key or stamp < 0:
            raise ValueError("Expected A or B, a nonempty ID and nonnegative nanoseconds")
        seen = first[source]
        if key in seen:
            duplicates += 1
            stamp = min(stamp, seen[key])
        seen[key] = stamp
    a, b = first.values()
    shared = a.keys() & b.keys()
    gaps = sorted((b[k] - a[k]) / 1_000_000 for k in shared)
    result = dict(matched=len(shared), only_a=len(a.keys() - b.keys()),
                  only_b=len(b.keys() - a.keys()), duplicates=duplicates,
                  a_first=sum(x > 0 for x in gaps), ties=gaps.count(0),
                  b_first=sum(x < 0 for x in gaps))
    if gaps:
        result["median_ms"] = median(gaps)
    if len(gaps) > 1:
        cuts = quantiles(gaps, n=20, method="inclusive")
        result.update(p05_ms=cuts[0], p95_ms=cuts[-1])
    return result, gaps


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_path", nargs="?", default="example.csv")
    args = parser.parse_args()
    with open(args.csv_path, encoding="utf-8-sig", newline="") as source:
        metrics, _ = compare(csv.DictReader(source))
    for name, value in metrics.items():
        print(f"{name:14} {value}")
