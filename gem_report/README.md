# The Living Oak: US heart gem report

A 63-page PDF of the US heart of the Ember Oak: the civilian government (Part I), the armed forces (Part II), and where they join (Part III), plus appendices.
Built December 7, 2026. The checked-in PDF and HTML are that build, with two later corrections: the cover carries the date and no personal byline, and the Space Force opener is the official NASA Roman Orion image.

## Files

| Path | What it is |
|---|---|
| `us_heart_gem_report.pdf` | The report: cover plus 62 body pages |
| `make_pdf.sh` | Rebuilds the PDF from the records: `./make_pdf.sh` |
| `scripts/` | `data.py` loads the records, `svg.py` draws the charts, `c_front.py`, `c_civ.py`, `c_mil.py` and `c_join.py` write the sections, `build.py` writes `body.html` and `cover.html`, `toc_pages.py` finds chapter pages, `proof.py` checks the pages, `privacy_scan.py` scans the text for mail addresses and phone numbers |
| `img/` | Cover photo and the Space Force opener |
| `raw/` | Cover photo master (`cover_src.jpg`, reduced for the repo), `toc_pages.json`, `toc_keys.json` |
| `body.html`, `cover.html` | The pages the PDF was printed from |

## How it is built

Chrome headless prints `cover.html` (full bleed) and `body.html` separately, then `pdfunite` joins them.
The body prints twice. The first pass finds each chapter's page, and the second fills in the contents page.
CSS margin boxes number the footers so that the printed page number equals the PDF page number.
`proof.py` checks four things on every page: there is text on it, no text runs off the page, the footer number matches the PDF page, and each contents entry lands on its page.
`privacy_scan.py` scans `body.html`, `cover.html` and the PDF text for mail addresses and phone numbers. It does not keep a list of family words, union or state-work terms, or emoji meanings.

A full rebuild also reads `us_people_map/orgs.csv`. That organization file is not in this repo, so `./make_pdf.sh` stops before it rewrites the pages. The PDF and HTML already here are the December 7 report.

## Outline

- 1: Cover. 2: Contents. 3: At a Glance.
- Part I, The Civilian Side (p. 4): ch. 1 Constitutional root and three branches (5), 2 Departments and agencies (9), 3 Key seats and holders (12), 4 Line of succession (14), 5 People map (16), 6 Verification (19).
- Part II, The Military Side (p. 21): ch. 7 Chain of command (22), 8 Joint Chiefs (24), 9 Department and services (25), 10 Space Force (27, full-page opener), 11 Combatant commands (34), 12 Echelons (36), 13 Reserves and Guard (37), 14 Defense agencies (39), 15 Installations by state (41), 16 Headcounts (44), 17 Legal backbone (46), 18 Who commands in a crisis (48).
- Part III, How the Two Sides Join (p. 51): ch. 19 Where civilian and military meet (52).
- Appendices: A Method and provenance (55), B Fact-check results (57), C UNVERIFIED list (59), D OPSEC line (61), E Round-3 open items (62), F Sources (63).

## Image credits

- **Cover.** "An aerial view of the Pentagon, Washington, D.C., May 15, 2023." DoD photo by U.S. Air Force Staff Sgt. John Wright (230515-D-KY598-1341). Public domain as a US federal work, via Wikimedia Commons: https://commons.wikimedia.org/wiki/File:An_aerial_view_of_the_Pentagon,_Washington,_D.C.,_May_15,_2023.jpg. Cropped for the cover. The full-resolution original of `raw/cover_src.jpg` is held off-repo at `/cursor/stores/bot/arutha_archive/originals/gem_report/cover_src.jpg` (SHA-256 `234b2b7117e6136f63b21b50fd9f0521ad082ea052bab8edc760266f17969caf`, sidecar `cover_src.jpg.sha256`). The repo copy is a 3600 by 2400 pixel JPEG at 300 DPI, about 1.91 MB, so a letter cover can still be cropped from it. `make_pdf.sh` prints `img/cover_print.jpg`.
- **Space Force opener.** The Carina Nebula Complex, from NASA's Nancy Grace Roman Space Telescope, released December 7, 2026. Credit: NASA, STScI, Caltech/IPAC. The image and the credit line were supplied together; the matching page on science.nasa.gov was not re-checked. The file in this tree is `img/space_opener.jpg`. The earlier Orion Nebula opener is `img/space_opener_nasa.jpg` and is used only if `space_opener.jpg` is missing.

## Record cleanups made on 2026-12-07 (before the build)

- `us_people_map/holders.csv`: a real `PTDO` verify_status. Row P05431 (William Toti) uses it, and its note says so. `us_people_map/README.md` lists the status values.
- `military/README.md`: the PTDO row is marked done. JTF-Bravo and JTF-Guantanamo stay in the map by name only, with no locations, and remain UNVERIFIED.

## Rules the report follows

- Public official sources only.
- Every UNVERIFIED mark is kept.
- Only senior officials are named.
- OPSEC: no deployments, ship assignments, coordinates, or unit locations below wing level. Wings and brigades carry no location, JTFs appear by name only, and armories are counts per state.
- No private material.
