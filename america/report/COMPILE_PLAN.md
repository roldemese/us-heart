# Compile plan: America report

**Title:** America: how the U.S. government keeps going.

**Allotment:** 190–200 pages, under a cap of about 200. The owner allotted the full range. The org chart is set in cards so the report uses that range. Word estimates use 450 words to a page and do not count the chart.

**Cover:** [cover.html](cover.html) is a separate file, so the cover can be swapped without a change to the body. It uses [cover_art.jpg](cover_art.jpg), the approved night view of the United States from orbit, and sets the title in the dark sky above the map. The Pentagon photograph stays on the gem report. This report does not use it.

**Tool:** [build.py](build.py).

```bash
python3 us_heart/america/report/build.py --check
python3 us_heart/america/report/build.py --place
```

`--check` prints the section list and writes nothing. `--place` prints the cover, then the body, and writes `america_report.pdf` here when the file is under about 5 MB and inside the page allotment. A larger file is written to `/cursor/stores/bot/arutha_archive/america_report/` instead. `npm run USA -- pdf` prints the repo path when the file is here.

The armed-forces section is the public org chart (`orgs_public.csv`) plus top-level leader seats (`leaders_public.csv`). It does not include installation lists, the `hq` column, unit-level personnel, or the rendered military tree. Echelon labels are copied as they stand. This build does not regrade units.

## Sections

| # | Section | Source |
|---|---|---|
| 0 | Cover | `report/cover.html`, `cover_art.jpg` |
| 1 | Cover sheet | `america/COVER_SHEET.md` |
| 2 | The Constitution, with the amendments, plus the verification note | `constitution/constitution.md`, `VERIFICATION.md` |
| 3 | Armed forces, org-chart level, top-level seats only | `06_military_org_chart/orgs_public.csv`, `leaders_public.csv` |
| 4 | Presidential succession | `succession/SUCCESSION_LINE.md`, `VACANCY_TRACKER.md` |
| 5 | Federal tree | `federal_tree/federal_tree.md` |
| 6 | Agency succession | `agency_succession/AGENCY_ORDERS.md` |
| 7 | Essential functions | `essential_functions/ESSENTIAL_FUNCTIONS.md` |
| 8 | Three branches | `three_branch/THREE_BRANCH_CONTINUITY.md` |
| 9 | U.S. Code manifest | `us_code/README.md`, `MANIFEST.md` |
| 10 | California | `california/CA_CONTINUITY.md` |
| 11 | Sources | `america/10_sources/README.md` |

Measured build, December 9, 2026, after the parent calls: 195 pages, 1,617,944 bytes, at `america_report.pdf`. The chart has 502 organizations.

| Section | Pages |
|---|---|
| Cover | 1 |
| Cover sheet | 2–3 |
| Contents | 4 |
| The Constitution | 5–15 |
| Armed forces, org-chart level | 16–172 |
| Presidential succession | 173–175 |
| Federal tree | 176–179 |
| Agency succession | 180–181 |
| Essential functions | 182–183 |
| Three branches | 184–185 |
| U.S. Code manifest | 186–191 |
| California | 192–193 |
| Sources | 194–195 |

Officeholders are current as of December 9, 2026. A name is printed only when an official page was read that day.
