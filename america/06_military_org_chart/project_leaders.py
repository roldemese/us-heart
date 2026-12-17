#!/usr/bin/env python3
"""Check the public top-level leader seats.

Reads leaders_public.csv and orgs.csv. Does not write either file.
Does not change echelon values. Unit-level personnel are refused.
"""
import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
HEART = HERE.parents[1]
ORGS = HEART / "military" / "orgs.csv"
SEATS = HERE / "leaders_public.csv"
TOP = {
    "national command",
    "department HQ",
    "joint advisory body",
    "service",
    "combatant command",
    "joint activity",
}
COLUMNS = (
    "org_id",
    "office",
    "holder",
    "rank",
    "seat_state",
    "source_url",
    "checked_date",
    "status",
    "note",
)
FORBIDDEN = ("hq", "notes", "installations", "leaders.csv", "unit-level")


def main():
    if not SEATS.is_file():
        print(f"not found: {SEATS}", file=sys.stderr)
        return 1
    with ORGS.open(newline="", encoding="utf-8") as handle:
        orgs = {row["id"]: row for row in csv.DictReader(handle)}
    with SEATS.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames != list(COLUMNS):
            print(f"header drifted: {reader.fieldnames}", file=sys.stderr)
            return 1
        rows = list(reader)
    seen = set()
    for row in rows:
        org_id = row["org_id"]
        if org_id in seen:
            print(f"duplicate seat {org_id}", file=sys.stderr)
            return 1
        seen.add(org_id)
        org = orgs.get(org_id)
        if org is None:
            print(f"unknown org {org_id}", file=sys.stderr)
            return 1
        if org["echelon"] not in TOP:
            print(f"{org_id} is {org['echelon']}, not a top-level command", file=sys.stderr)
            return 1
        if row["status"] not in ("VERIFIED", "UNVERIFIED"):
            print(f"bad status on {org_id}", file=sys.stderr)
            return 1
        if row["status"] == "UNVERIFIED" and row["holder"].strip():
            print(f"{org_id} names a holder that was not confirmed", file=sys.stderr)
            return 1
        if row["checked_date"] != "2026-12-09":
            print(f"{org_id} checked date is not 2026-12-09", file=sys.stderr)
            return 1
        blob = " ".join(row.values()).lower()
        for word in FORBIDDEN:
            if word in blob:
                print(f"{org_id} carries {word}", file=sys.stderr)
                return 1
    print(f"ok {len(rows)} top-level seats")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
