"""Summarise parcel data and list delayed parcels."""
import csv
from collections import defaultdict
from pathlib import Path

DELAY_HOURS = 24
HERE = Path(__file__).parent


def load_parcels(path):
    """Read the CSV file and convert numbers from text."""
    with open(path, newline="") as file:
        return [
            {**row,
             "weight_kg": float(row["weight_kg"]),
             "hours_in_hub": int(row["hours_in_hub"])}
            for row in csv.DictReader(file)
        ]


def summarise(parcels):
    """Return count, weight and delays for each destination."""
    summary = defaultdict(lambda: {"count": 0, "weight": 0.0, "delayed": []})
    for parcel in parcels:
        entry = summary[parcel["destination"]]
        entry["count"] += 1
        entry["weight"] += parcel["weight_kg"]
        if parcel["hours_in_hub"] > DELAY_HOURS:
            entry["delayed"].append(parcel["parcel_id"])
    return dict(summary)


def build_report(summary):
    lines = ["Parcel report", "-------------"]
    for city, data in sorted(summary.items()):
        delayed = ", ".join(data["delayed"]) or "none"
        lines.append(f"{city}: {data['count']} parcels, "
                     f"{data['weight']:.1f} kg, delayed: {delayed}")
    return "\n".join(lines)


if __name__ == "__main__":
    try:
        report = build_report(summarise(load_parcels(HERE / "parcels.csv")))
    except FileNotFoundError:
        raise SystemExit("parcels.csv was not found next to analyzer.py")
    print(report)
    (HERE / "report.txt").write_text(report + "\n")
