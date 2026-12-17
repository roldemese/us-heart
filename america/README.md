# America: a citizen's view of the U.S. heart

DRAFT. Checked 2026-12-09 (America/Los_Angeles).

This folder is a view over `us_heart/`. It does not replace those files. The one-page summary is [COVER_SHEET.md](COVER_SHEET.md). The strand map is [BACKBONE.md](BACKBONE.md).

```bash
npm run USA
npm run usa
node us_heart/america/usa.mjs
```

`USA` is the command. `npm run usa` is the same command. Further commands: `cover`, `status`, `sources`, `pdf`, `find <word>`, and a layer name (`constitution`, `succession`, `government`, `functions`, `branches`, `military`, `code`, `california`, `timeline`). The command is read-only. It does not open `leaders.csv`, installations, raw downloads, or the evidence dump. Current officeholders are in [OFFICEHOLDERS.md](OFFICEHOLDERS.md). Top-level military seats are in [leaders_public.csv](06_military_org_chart/leaders_public.csv).

| Folder | Source it points at |
|---|---|
| [01_constitution/README.md](01_constitution/README.md) | `constitution/` |
| [02_presidential_succession/README.md](02_presidential_succession/README.md) | `succession/` |
| [03_government_map/README.md](03_government_map/README.md) | `federal_tree/`, `agency_succession/` |
| [04_keeping_government_running/README.md](04_keeping_government_running/README.md) | `essential_functions/`, `policy_stack/` |
| [05_three_branches/README.md](05_three_branches/README.md) | `three_branch/` |
| [06_military_org_chart/README.md](06_military_org_chart/README.md) | `military/`, org-chart columns only |
| [07_us_code/README.md](07_us_code/README.md) | `us_code/` manifest |
| [08_states/california/README.md](08_states/california/README.md) | `california/` |
| [09_timeline/README.md](09_timeline/README.md) | `timeline/` |
| [10_sources/README.md](10_sources/README.md) | `evidence/` links, not copies |
| [OFFICEHOLDERS.md](OFFICEHOLDERS.md) | Who holds office, current as of December 9, 2026 |
| [report/COMPILE_PLAN.md](report/COMPILE_PLAN.md) | The full-pages PDF plan, `report/cover.html`, and `report/build.py` |

`gem_report/`, scratch downloads, and the old package proposal are not part of this view.

Questions that still need the owner are in [NEEDS_OWNER.md](NEEDS_OWNER.md).
