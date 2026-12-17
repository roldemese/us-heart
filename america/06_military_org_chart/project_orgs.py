#!/usr/bin/env python3
"""Project military/orgs.csv to the public org-chart columns.

Reads only orgs.csv. Copies echelon and parent_check unchanged.
Does not read installations, leader seats, guard rows, or the hq column.
"""
import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
HEART = HERE.parents[1]
SOURCE = HEART / "military" / "orgs.csv"
DEST = HERE / "orgs_public.csv"
COLUMNS = (
    "id",
    "parent_id",
    "name",
    "echelon",
    "service",
    "type",
    "legal_basis",
    "status",
    "parent_check",
)
FORBIDDEN = ("hq", "notes", "source_url", "installations", "leaders")


def main():
    if not SOURCE.is_file():
        print(f"not found: {SOURCE}", file=sys.stderr)
        return 0
    with SOURCE.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        missing = [name for name in COLUMNS if name not in (reader.fieldnames or [])]
        if missing:
            print(f"source is missing columns: {', '.join(missing)}", file=sys.stderr)
            return 1
        rows = list(reader)
    with DEST.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=COLUMNS, lineterminator="\n", extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            writer.writerow({key: row.get(key, "") for key in COLUMNS})
    text = DEST.read_text(encoding="utf-8")
    for word in FORBIDDEN:
        if word in COLUMNS:
            print(f"refusing forbidden column {word}", file=sys.stderr)
            return 1
    header = text.splitlines()[0].split(",")
    if header != list(COLUMNS):
        print("header drifted", file=sys.stderr)
        return 1
    print(f"wrote {len(rows)} rows to {DEST.relative_to(HEART.parents[0])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
