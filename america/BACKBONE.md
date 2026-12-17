# Backbone: how these strands connect

Checked 2026-12-09 (America/Los_Angeles). Public pages only.

## america.gov is not the map

[america.gov](https://www.america.gov/) answers questions. It is not archived and it is not a redirect. The homepage says it uses SI to answer from official government sources, with no ads, and that a conversation is not kept. [About](https://www.america.gov/about) describes that answer service. It does not list departments, branches, or states.

[america.gov/sitemap.xml](https://america.gov/sitemap.xml) is the only sitemap the site's robots file advertises. On 2026-12-09 it contained nine product URLs: `/`, `/privacy`, `/how-it-works`, `/about`, `/faq`, `/releases`, `/privacy-policy`, `/terms`, and `/status`. There is no agency index and no branch map. It cannot show how the strands of this guide connect.

## USA.gov is the backbone

USA.gov's HTML path `/sitemap` returned HTTP 404 on 2026-12-09. The site map that did load is [usa.gov/sitemap.xml](https://www.usa.gov/sitemap.xml). It is a long public URL list. This guide does not copy that list. It uses the civic pages below, which are in the sitemap and which were opened the same day.

| Strand in this view | What USA.gov says | Page opened 2026-12-09 |
|---|---|---|
| Constitution, three branches, courts, Congress | The Constitution divides the federal government into three branches: legislative (Senate and House), judicial (Supreme Court and other federal courts), and executive (president, vice president, and cabinet). Each branch can check the others. | [Branches of the U.S. government](https://www.usa.gov/branches-of-government). The page says last updated March 2, 2026 |
| Presidential succession | If the president cannot serve, the duties pass in a listed order of 18 offices, from the Vice President through the Secretary of Homeland Security. The page names the Constitution and the Presidential Succession Act of 1947. The controlling text in this repo is 3 U.S.C. 19 | [Order of presidential succession](https://www.usa.gov/presidential-succession). The page says last updated March 2, 2026 |
| Federal tree and agency succession | An A–Z index of departments, agencies, and other public bodies | [Agency index](https://www.usa.gov/agency-index) |
| Essential functions and the policy stack | Not a separate USA.gov essay. They sit with the executive branch, which has to keep governing. The texts are the FEMA directives linked from the cover sheet | [FEMA continuity resources](https://www.fema.gov/emergency-managers/national-preparedness/continuity/documents) |
| Armed forces, org chart | The president is commander in chief (branches page). USA.gov also has pages for the department, the Joint Chiefs, and the unified combatant commands. This guide does not copy addresses or phone numbers from those pages | [Branches](https://www.usa.gov/branches-of-government), [unified combatant commands](https://www.usa.gov/agencies/unified-combatant-commands) |
| U.S. Code | The statute text is the House Office of the Law Revision Counsel release, not a USA.gov essay | [uscode.house.gov/download.html](https://uscode.house.gov/download.html), as already recorded in `us_code/VERIFICATION.md` |
| States, California first | A directory of states and territories, including California | [State governments](https://www.usa.gov/state-governments) |
| Saved evidence | The official texts already stored under `us_heart/evidence/`. The index is [10_sources/README.md](10_sources/README.md) | — |

The Joint Chiefs page and the Department of Defense page are in the USA.gov sitemap. They were not opened line by line on 2026-12-09. Treat any claim that depends on those two pages as **UNVERIFIED** until they are read. The combatant-commands page was opened. Only its title is used here. Its street address is not copied.

## What this repo adds

USA.gov tells a citizen where the branches, the succession list, the agencies, and the states are. This view points from those ideas to the longer drafts already in `us_heart/`: the Constitution file, the succession check, the federal tree, agency orders, essential functions, the policy stack, the three-branch notes, the military org chart, the U.S. Code manifest, California, the timeline, and the saved evidence.
