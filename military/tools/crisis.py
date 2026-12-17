#!/usr/bin/env python3
"""Writes who_commands_in_a_crisis.md and guard_status_by_state.csv from the local U.S. Code copy, orgs.csv and the NORTHCOM About page copy."""
import csv, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
from usc_text import section
from r2_data import USC, TODAY
O = list(csv.DictReader(open(os.path.join(ROOT, 'orgs.csv'))))
def quote(t, s, start, n=420):
    x = section(t, s); assert x, (t, s); i = x.find(start); assert i >= 0, (t, s, start)
    x = x[i:]; x = re.split(r'\s\(\s?(?:Added|Aug\.|Pub\.|June|Sept\.)', x)[0]
    return x if len(x) <= n else x[:n].rsplit(' ', 1)[0] + ' ...'
START = {('10','12406'): 'Whenever', ('32','325'): 'each member of the Army', ('18','1385'): 'Whoever', ('10','251'): 'Whenever there is an insurrection', ('10','252'): 'Whenever the President considers that unlawful',
         ('10','253'): 'The President, by using', ('10','254'): 'Whenever the President considers it necessary', ('10','255'): 'For purposes of this chapter'}
def first(t, s, n=330): return quote(t, s, START[(t, s)], n)
# ---- per-state table
terr = {'Guam', 'Puerto Rico', 'Virgin Islands'}
rows = []
for r in O:
    m = re.match(r'Joint Force Headquarters - (.*?)( National Guard)?$', r['name'])
    if not m: continue
    nm = m.group(1).strip(); u = re.search(r'https?://\S+', r['notes']); url = u.group(0).rstrip('.;') if u else ''
    if nm == 'District of Columbia':
        cmd = "The President is the Commander in Chief of the D.C. Guard under D.C. law (D.C. Code; not in the local U.S. Code copy: UNVERIFIED). Under 10 U.S.C. 12406 federal call-up orders go through the commanding general of the D.C. Guard."
        kind = 'district'
    elif nm in terr:
        cmd = f"The Governor of {nm} commands the Guard in non-federal status (UNVERIFIED: territorial law not read; 32 U.S.C. 101 treats {nm} as a 'State' for Guard purposes)."
        kind = 'territory'
    else:
        cmd = f"The Governor of {nm} commands the Guard in non-federal status (10 U.S.C. 12406: federal call-up orders are issued through the governors)."
        kind = 'state'
    rows.append(dict(jurisdiction=nm, kind=kind, jfhq_org_id=r['id'], who_commands_non_federal=cmd,
        state_active_duty="State orders, state pay, state law.",
        title_32="Federal pay and rules, still under the Governor's command (32 U.S.C. 502(f): the Guard may be ordered to training or other duty at the request of the President or the Secretary of Defense)." if kind != 'district' else "Federal pay and rules under 32 U.S.C. 502(f); D.C. command line as in the left column.",
        title_10="Only after a call into Federal service (10 U.S.C. 12406; 12301; 251-253). Members are then relieved from Guard duty in the State (32 U.S.C. 325) and the President commands.",
        current_status="NOT TRACKED here. Orders change day to day; check the Guard Bureau and state releases. UNVERIFIED.",
        state_guard_site=url, source_url='https://www.nationalguard.mil/Resources/State-Websites/', checked_date=TODAY, status='UNVERIFIED' if kind != 'state' else 'VERIFIED',
        verify_method='statute', parent_check='yes'))
rows.sort(key=lambda r: r['jurisdiction'])
cols = list(rows[0].keys())
with open(os.path.join(ROOT, 'guard_status_by_state.csv'), 'w', newline='', encoding='utf8') as f:
    w = csv.DictWriter(f, cols); w.writeheader(); w.writerows(rows)
assert len(rows) == 54, len(rows)
tab = "| Jurisdiction | Non-federal commander | State Guard site | JFHQ id |\n|---|---|---|---|\n" + "\n".join(
    f"| {r['jurisdiction']} | {'Governor' if r['kind']=='state' else ('President (D.C. law, UNVERIFIED)' if r['kind']=='district' else 'Governor (UNVERIFIED)')} | {r['state_guard_site'] or '(not listed)'} | `{r['jfhq_org_id']}` |" for r in rows)
NC = open(os.path.join(ROOT, 'raw', 'cocom', 'northcom_about.md'), encoding='utf8').read()
def ncq(rx): rx = rx.replace(' ', r'[\s\u00a0]+'); m = re.search(rx, NC, re.S); assert m, rx; return re.sub(r'\s+', ' ', m.group(0))
ncr = ncq(r'Joint Task Force-National Capital Region \(JTF-NCR\) is a joint subordinate command.*?JOA\)\.')
nc1 = ncq(r'U\.S\. Northern Command \(USNORTHCOM\) was established.*?defending North America\.')
nc2 = ncq(r'The commander of USNORTHCOM also commands the North American Aerospace Defense Command \(NORAD\).*?continental United States\.')
md = f"""# Who commands in a crisis (DRAFT, {TODAY} PT)

Draft for the 🇺🇸 heart. Public, official, unclassified sources only. Statute text is read from the local U.S. Code copy (release point 119-149);
the NORTHCOM lines are read from northcom.mil. Nothing here is legal advice, and nothing here tracks live orders. Cites were graded OK on 2026-12-07.

## The short version
- **Regular forces:** orders run from the President to the Secretary of Defense (also styled Secretary of War) to the combatant commander, "unless otherwise directed by the President" (10 U.S.C. 162(b)).
- **The Guard has three statuses.** Under a Governor in **state active duty** (state law and pay); under a Governor in **Title 32** (federal pay and rules, 32 U.S.C. 502(f)); or in **Title 10**, in federal service, under the President.
- **Troops and police work.** The criminal statute on using the military as a posse comitatus names the Army, Navy, Marine Corps, Air Force **and Space Force** (18 U.S.C. 1385).
- **Coast Guard.** It is a service in the Department of Homeland Security, except when it operates as a service in the Navy (14 U.S.C. 103).
- **Homeland and continuity.** NORTHCOM/NORAD and JTF-NCR are the standing commands for defense of the homeland and the Washington region.

## 1. Chain of command (10 U.S.C. 162)
"{quote('10','162','Unless otherwise directed',420)}" ([10 U.S.C. 162(b)]({USC(10,162)}))
Forces assigned to a combatant command are under that commander (162(a)(4)); all other forces stay under their military department.

## 2. National Guard: Title 32 versus Title 10
| Status | Who commands | Who pays | Where it comes from |
|---|---|---|---|
| State active duty | The Governor | The State | State law |
| Title 32 (federal funding, state control) | The Governor | The United States | 32 U.S.C. 502(f): the Guard "may ... be ordered to perform training or other duty" at the request of the President or Secretary of Defense ([text]({USC(32,502)})) |
| Title 10 (federal service) | The President, through the chain of command | The United States | 10 U.S.C. 12406 (invasion, rebellion, or the President is unable with the regular forces to execute the laws); 12301 (reserve components generally); 251-253 (below) |

- 10 U.S.C. 12406: "{first('10','12406',420)}" Orders go "through the governors of the States or, in the case of the District of Columbia, through the commanding general of the National Guard of the District of Columbia" ([text]({USC(10,12406)})).
- 32 U.S.C. 325: "{first('32','325',300)}" ([text]({USC(32,325)})).
- The Guard Bureau is "the channel of communications on all matters pertaining to the National Guard ... between (1) the Department of the Army and Department of the Air Force, and (2) the several States" (10 U.S.C. 10501(b)). It is a channel, not a command line.

### One row per state and territory
Each row is the legal default. **Current orders are not tracked here** (they change and are reported by the Guard Bureau and the states). The full table, with the status columns, is `guard_status_by_state.csv`.

{tab}

## 3. Posse comitatus: 18 U.S.C. 1385 and the Space Force
"{first('18','1385',520)}" ([text]({USC(18,1385)}))
The section was amended by Pub. L. 117-81, div. A, title X, sec. 1045(a), Dec. 27, 2021 (135 Stat. 1904), which "substituted 'Army, the Navy, the Marine Corps,' for 'Army or' and inserted ', or the Space Force' after 'Air Force'" (local U.S. Code amendment note). Before that the text named only the Army and Air Force.
The text bars use "except in cases and under circumstances expressly authorized by the Constitution or Act of Congress"; the Insurrection Act sections below are the main such Acts.

## 4. Insurrection Act: 10 U.S.C. 251-255
| Section | What it says (local text) |
|---|---|
| [251]({USC(10,251)}) | {first('10','251',300)} |
| [252]({USC(10,252)}) | {first('10','252',300)} |
| [253]({USC(10,253)}) | {first('10','253',300)} |
| [254]({USC(10,254)}) | {first('10','254',300)} |
| [255]({USC(10,255)}) | {first('10','255',300)} |

## 5. Coast Guard transfer (14 U.S.C. 103), one line
"{quote('14','103','Upon the declaration of war',250)}" ([14 U.S.C. 103]({USC(14,103)}))

## 6. Washington region and the homeland: JTF-NCR and NORTHCOM/NORAD
Per northcom.mil (read {TODAY} PT):
- {nc1}
- {nc2}
- {ncr}

Map rows: `MIL-COCOM-NORTHCOM`, `MIL-NORAD`, `MIL-COCOM-NORTHCOM-JTF-NCR`, and Army service component `MIL-USA-USAWHC` (U.S. Army Western Hemisphere Command, which northcom.mil calls the Army service component for NORTHCOM and SOUTHCOM).
Continuity of government has its own plans that are not public; this page does not describe any.

## What is not here
- Live status of any Guard unit or deployment (not tracked, by design).
- Any plan, location, readiness or movement information.
- D.C. Guard command law (D.C. Code) and territorial law: not read, marked UNVERIFIED.
"""
open(os.path.join(ROOT, 'who_commands_in_a_crisis.md'), 'w', encoding='utf8').write(md)
print('ok', len(md), len(rows))
