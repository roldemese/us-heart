# 🇺🇸 U.S. military map: DRAFT (round 2)

Staged 2026-12-07 (America/Los_Angeles) for the American heart of the Ember Oak. Round 2 is the map in this folder. The frozen round-1 input and the answer files used to build it are not in this repo, so the round-2 builder is not re-run from this tree.

## Rules in force
- **Sources.** Public, official, unclassified only (war.gov, service and COCOM .mil sites, uscg.mil, nationalguard.mil, DMDC, congress.gov nomination pages, the local U.S. Code copy at `../us_code`, release point 119-149). No deployment locations, ship positions, readiness, troop movements, or anything sensitive or leaked. When in doubt, leave it out.
- **People.** Names only for Senate-confirmed civilians, 3- and 4-star leaders, COCOM commanders, service chiefs and senior enlisted advisors. Below that, positions only. No rank-and-file, family, addresses, contact info or personal socials.
- **OPSEC rule (reworded in round 2).** *No CENTCOM forward/contingency HQs; public peacetime fleet HQs allowed.* NAVCENT/5th Fleet in Bahrain stays. Qatar, Kuwait and similar forward sites are left out. Street addresses were removed (NAVWAR, NAVSUP). The address text is not kept in this tree.
- **Provenance on every record:** `source_url`, `checked_date` (2026-12-07 PT), `status`, `verify_method`, `parent_check`.
  - `status` is the **only trust tier**: VERIFIED or UNVERIFIED. An `agent-read` row with `parent_check=unchecked` is never VERIFIED. VERIFIED needs `parent_check` of `yes` or `n/a`. A row with `unverified_fields` is UNVERIFIED.
  - `verify_method`: `direct-read` (the official page was read), `agent-read` (a retrieval agent read it), `indexed-copy` (a search-indexed copy of the official page; direct fetch failed), `statute`, `people-map-link`, `discovery-only` (no official source, always UNVERIFIED).
  - `parent_check`: `yes` (the official page states the parent), `implied`, `no` (contradicted or not found), `unchecked`, `n/a`.
  - jcs.mil rows are `indexed-copy`, except Caine and Mahoney, which are `direct-read` via the war.gov Mailing Addresses page.
- **Stable IDs.** Leaders are keyed to the seat (org + title): `MIL-S-<ORG>-<TITLE>`, with the round-1 id kept in `legacy_id`. Installations are keyed to the source feature: `MIL-I-MIRTA-<OBJECTID>`; Guard armories roll up to `MIL-I-NGARMORY-<ST>`. People get `MIL-PER-<name>` (one person can hold two seats). IDs are minted once; a retired ID is marked in `id_registry.csv` (`state=retired`, `replaced_by`) and never deleted. `id_crosswalk.csv` maps every old ID to its new one(s).

## Files (counts as of this build)
| File | Rows | UNVERIFIED | What |
|---|---|---|---|
| `orgs.csv` | 502 | 47 | Org tree |
| `leaders.csv` | 105 | 10 | Senior-official **seats**; 79 named, others position-only, vacant or linked to the people map |
| `installations.csv` | 583 | 0 | 532 sites by name and state, plus 51 state roll-up rows covering 172 Guard armories, each linked to the state's Guard site |
| `headcounts.csv` | 35 | 1 | DMDC, OPM and NDAA figures |
| `legal_backbone.csv` / `.md` | 124 | 0 | Statute sections read from the local U.S. Code |
| `guard_status_by_state.csv` | 54 | 4 | One row per state, territory and DC: who commands, Title 32, Title 10. Current orders are "NOT TRACKED" (no live-deployment claims) |
| `who_commands_in_a_crisis.md` | — | — | Guard Title 32 vs Title 10, 14 USC 103, 18 USC 1385 (Space Force since PL 117-81), 10 USC 251-255, JTF-NCR, NORTHCOM/NORAD |
| `id_registry.csv`, `id_crosswalk.csv` | 2156, 808 | — | 1349 active, 807 retired; old to new id |
| `change_log.md`, `build_stats.json` | — | — | What round 2 changed, build counts |
| `military_tree.md`, `military_overview.mmd`, `space_force.mmd`, `viewer.html` | — | — | Rendered views. `viewer_screenshot_2026-12-07.png` is a headless Chrome capture of the viewer |
| `redteam_sample.csv` (round 1, 38) and `redteam_sample_round2.csv` (round 2, 42) | — | — | Fact-check samples |
| `tools/` | — | — | Build, render, crisis, and attach scripts. Their frozen round-1 input is not in this repo |

**UNVERIFIED rows: 58** (47 orgs, 10 leaders, 1 headcount) plus 4 Guard-status rows. Parent links are yes 458, implied 33, unchecked 9, and n/a 2. The December 9, 2026 parent calls removed the separate AFSPACE row and left the 25th Infantry Division implied under I Corps. Eighth Army stays under the Army root, and that parent link is implied.

`tools/build_military_map.py` is the round-1 builder and is not re-run. `people_map_update.py` and `attach_federal_tree.py` edit files outside this folder and are one-time steps. Paths in those tools are repo-relative.

## What round 2 changed
- **Seats.** Cao holds two seats (Acting SecNav and the confirmed Under Secretary) under one person id. Toti is **PTDO**, not ACTING, and his row is UNVERIFIED: Wikipedia (Sept. 15) and USNI (Dec. 2) disagree and both are kept as dated sources. PN1273 was received 2026-09-14 (Cao PN1273-4, Toti PN1273-22). The 10 USC 8013(a) seven-year waiver applies to Cao's Secretary seat, not Toti's. The CSA seat is vacant with LaNeve performing the duties (PN1509). L-082 is now CMSgt Jacob C. Simmons. A vacant J5 row was added (UNVERIFIED). COCOM senior-enlisted rows are keyed to the office with the name as a dated field.
- **Fixes.** DEL13 HQ and SYD80 subtitle are UNVERIFIED; the DEL13 note mentions the interim director. NECC parent is USFF (OPNAVINST 5400.45B, SNDL Ref B, Echelon 3), with a Pacific dual-hat. The same document put 4th Fleet under NAVSOUTH, not USFF, so that link was fixed.
- **Gaps filled.** SOUTHCOM and CENTCOM Marine and SOC components, Space Deltas 5 and 15 (from spaceforces-space.mil), 15 Army brigades and 93 Air Force wings (name, parent, state only).
- **Parent links.** `unchecked` went from 204 to 97 (Navy echelons, NAF hubs, III MEF, CFC deltas, STARCOM deltas, Coast Guard districts and Guard JFHQs checked against official pages and statute). Still unchecked: 28 Space Force, 19 Army, 17 Air Force, 16 Marine Corps, 7 Navy (NAVAIR, NAVWAR, NAVFAC, NAVSUP, NAVSPACE, MSC and the strike-group definition), 5 Coast Guard, 5 joint. NAVSPACE, MSC and USARC stay `unchecked` as ordered.
- **People map and federal tree.** `us_people_map/holders.csv` rows P05066 (Telle), J-IND-CSA, P05416 and P05431 were updated, and positions.csv P05066 now reads `SECRETARY OF THE ARMY [Acting]`. This map is attached under federal_tree EX-12, and the 3 USC 19 entry #6 (`federal_tree`, `succession.json`, `SUCCESSION_LINE.md`) points at seat `MIL-S-OSW-SECRETARY-OF-DEFENSE` (legacy MIL-L-001, people map P08738) under the statutory title "Secretary of Defense".

## Fact-check, round 2 (2026-12-07 PT)
`redteam_sample_round2.csv`: 42 records. Each check tests that the CSV says the claim and that a saved official page or statute text contains the support.
- **Errors: 0 of 42.** **Not supported by a saved page: 1 of 42** (the J5 vacancy: no saved official page states it; the row is UNVERIFIED by design). 3 checks are record-state checks (UNVERIFIED rows that should stay UNVERIFIED), not page evidence.
- **Found and fixed during the check:** the earlier Simmons bio URL returns a 404 page (and it had not been fetched directly). The row now cites a live spacecom.mil imagery page and a 2026-08-03 spacecom.mil article, both of which name Simmons as Command Senior Enlisted Leader.
- The round-1 sample (38 records: 1 error, 6 defects) is unchanged. Treat this as a sample, not a proof: it leans on the rows round 2 touched.

## Open items
1. 9 orgs still have `parent_check=unchecked`: seven generic echelon placeholders, Space Base Delta 3, and Marine Forces South. The December 9, 2026 parent calls left the 25th Infantry Division implied under I Corps, and left Eighth Army under the Army root. A 2023 USARPAC brochure places Eighth Army under USARPAC, and that conflicts with army.mil/organization.
2. The J5 vacancy, the S3 deputy chief row, DEL13's HQ, the SYD80 subtitle, and Toti's PTDO end date are UNVERIFIED.
3. Marine, Army and Air Force wings and brigades carry name, parent and state only; the MIRTA vintage is about Sept. 2025, so base names may lag.
4. federal_tree `federal_tree.md` / `federal_tree.json` carry 2026-12-03 hand edits that `build_tree.py` does not reproduce. Those two files were edited in place. The builder was not re-run, and it was not overwritten from an older copy.
5. Done 2026-12-07: `holders.csv` now has a real `PTDO` status value and Toti's P05431 row uses it.
6. Decided 2026-12-07: JTF-Bravo and JTF-Guantanamo stay, by name only and without locations (publicly named SOUTHCOM task forces). They remain UNVERIFIED until the parent link is read on a live official page.
