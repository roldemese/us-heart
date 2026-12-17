# America: how the U.S. government keeps going

*A citizen's guide to continuity of government. DRAFT for review. Public official sources only. Every claim in the linked pages carries a source and a checked date. Anything unconfirmed is marked **UNVERIFIED**. Checked 2026-12-09, America/Los_Angeles.*

## Why this exists

The Constitution promises that the government of the people keeps working, even in the worst hour. This guide shows, in plain words and with links to the official texts, who steps in if a leader cannot serve, which functions must never stop, how Congress, the courts, and the executive branch each carry on, and how the armed forces answer to civilian leaders. It is meant for any citizen, not for specialists.

The folders here are a view. The files under `us_heart/` stay the source. This page does not copy a statute over those texts.

## How the strands connect

[america.gov](https://www.america.gov/) was opened on 2026-12-09. It is live. It is an answer page, not a directory of departments. Its sitemap, [america.gov/sitemap.xml](https://america.gov/sitemap.xml), lists the product pages only: home, privacy, how it works, about, faq, releases, privacy policy, terms, and status. The homepage says it uses SI to answer from official government sources. That sitemap cannot be the backbone for these strands.

The backbone is USA.gov, checked the same day. The detail and the links are in [BACKBONE.md](BACKBONE.md). In short: the Constitution divides the federal government into legislative, judicial, and executive branches ([USA.gov, branches of government](https://www.usa.gov/branches-of-government), page dated March 2, 2026). Congress is the legislative branch. The Supreme Court and the other federal courts are the judicial branch. The president, the vice president, and the cabinet are the executive branch, and the president is commander in chief. The vice president becomes president if the president cannot serve. Cabinet officers are nominated by the president and approved by the Senate. The agency index is the A–Z of departments and agencies. The state page is where a state layer begins. California is the first state layer in this view.

## The map

| Layer | The question it answers | Where to read |
|---|---|---|
| **1. The Constitution** | What does the founding text say about vacancy, succession, and the three branches? | [01_constitution/README.md](01_constitution/README.md). 27 amendments, archives.gov text checked against senate.gov and GPO |
| **2. Presidential succession** | Who becomes President, in what order? | [02_presidential_succession/README.md](02_presidential_succession/README.md). 3 U.S.C. 19 lists 18 offices. The saved release-point text shows no amendment after Pub. L. 109-177 (2006). The succession file marks all 15 Cabinet confirmations VERIFIED |
| **3. The federal government** | What are the parts of the government, and how do they connect? | [03_government_map/README.md](03_government_map/README.md). 57-entry federal tree, and each department's order of succession |
| **4. Keeping government running** | Which functions must continue, and under what rules? | [04_keeping_government_running/README.md](04_keeping_government_running/README.md). The 8 National Essential Functions, and the policy stack from EO 12656 through the FEMA directives |
| **5. Three branches** | How do Congress and the courts keep working if members are lost or the capital is unusable? | [05_three_branches/README.md](05_three_branches/README.md). Quorum, House rules, the 17th Amendment, and the federal courts |
| **6. The armed forces, as an org chart** | Who is in charge of whom, and who commands in a crisis? | [06_military_org_chart/README.md](06_military_org_chart/README.md). 502 organizations. Parent links: yes 458, implied 33, unchecked 9, n/a 2. AFSPACE is an alternate designation of First Air Force. The 25th Infantry Division stays under I Corps (implied). Eighth Army stays under the Army root. Civilian control. The Guard under state or federal orders |
| **7. The law** | What is the current text of federal law? | [07_us_code/README.md](07_us_code/README.md). U.S. Code release point Public Law 119-149, November 23, 2026. Manifest, official links, and checksums |
| **8. Your state** | How does a state do the same? | [08_states/california/README.md](08_states/california/README.md). First state layer |
| **9. What changed** | What moved on the days already written? | [09_timeline/README.md](09_timeline/README.md). One dated file per day. This tree has December 2, 3, and 4, 2026 |

A draft count of "456 parent links read" does not match `military/orgs.csv` on this tree (402 yes, 97 unchecked, 2 n/a, 2 no). That 456 figure is **UNVERIFIED** here. The row counts above are the csv.

## How to read it

- **VERIFIED**: the official text or record was read and is linked.
- **UNVERIFIED**: an open question, or a source that was not found. It does not mean something is wrong.
- Public information only. The armed-forces section stays at the organization-chart level: no locations of forces, movements, or readiness.

## What is honestly not known

- The full text of the current national continuity policy. PPD-40 is known only through quotations. The text of NSM-32 is not public. See [POLICY_STACK.md](../policy_stack/POLICY_STACK.md).
- Whether each officer in the succession line meets the Constitution's age, birth, and residency tests. Official biographies rarely say, so most rows stay UNVERIFIED. See [SUCCESSION_LINE.md](../succession/SUCCESSION_LINE.md).
- A handful of agency orders of succession (for example Energy and Education) were not found in the Federal Register. See [AGENCY_ORDERS.md](../agency_succession/AGENCY_ORDERS.md).
- Some armed-forces parent links rest on a page that lists a unit without stating who it reports to. Those rows say `parent_check=unchecked`.
- `military/round3_parent_check.md` is named in an earlier outline and is not in this tree.

## Start here, then go deeper

1. Read the Constitution: [archives.gov transcript](https://www.archives.gov/founding-docs/constitution-transcript). Checked 2026-12-09. The page is the National Archives transcription, opening "We the People".
2. Read the succession statute: [3 U.S.C. 19, govinfo (2023 edition)](https://www.govinfo.gov/content/pkg/USCODE-2023-title3/html/USCODE-2023-title3-chap1-sec19.htm). Checked 2026-12-09. The section is "Vacancy in offices of both President and Vice President". The amendment note ends at Pub. L. 109-177 (2006). The same operative list is in the local release-point extract, [3usc19_119-149.txt](../evidence/usc/3usc19_119-149.txt). The outline's uscode.house.gov granule link returned HTTP 404 on 2026-12-09, so it is not cited as a live page. That URL is **UNVERIFIED**.
3. See what FEMA publishes on continuity: [fema.gov continuity resources](https://www.fema.gov/emergency-managers/national-preparedness/continuity/documents). Checked 2026-12-09. The page is "Continuity Resources" and lists the Federal Continuity Directives the essential-functions page already uses.
4. Open [SUCCESSION_LINE.md](../succession/SUCCESSION_LINE.md) for the line itself, [OFFICEHOLDERS.md](OFFICEHOLDERS.md) for who holds office as of December 9, 2026, or run `npm run USA` for this map. `npm run usa` is the same command.

*Built from public records so every citizen can check the craft.*
