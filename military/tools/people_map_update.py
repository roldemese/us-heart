#!/usr/bin/env python3
"""Round-2 edit of us_people_map/holders.csv and one title in positions.csv.
Idempotent: sets fixed values on four rows. The people map is the repo folder next to us_heart."""
import csv, io, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
PM = os.path.abspath(os.path.join(HERE, '..', '..', '..', 'us_people_map')) + os.sep
raw = open(PM + 'holders.csv', newline='', encoding='utf8').read()
rows = list(csv.reader(io.StringIO(raw))); hdr = rows[0]; ix = {c: i for i, c in enumerate(hdr)}
chk = io.StringIO(); csv.writer(chk).writerows(rows)
if chk.getvalue() != raw: sys.exit('holders.csv would not round-trip byte-for-byte; stopping before any edit')
T = '2026-12-07'
EDIT = {
 'P05066': dict(holder_name='Adam R. Telle', start='2026-09-03', end='', source_url='https://www.army.mil/leaders/sa', checked_date=T, verify_status='ACTING', prior_holder_name='Daniel Driscoll',
   prior_source_url='https://www.senate.gov/legislative/nom_confc.htm', verify_source_url='https://www.army.mil/leaders/sa',
   verify_note="Official army.mil bio: Acting Secretary of the Army, designated 2026-09-03. Daniel Driscoll (confirmed 2025-02-25, PN12-12) stepped down 2026-09-02 (Stars and Stripes 2026-09-04). Telle holds the PAS office Assistant Secretary of the Army (Civil Works) (confirmed 2025-08-02, PN55-43). Under Secretary Obadal was not designated. No SecArmy nominee found (UNVERIFIED; search not exhaustive). Source: military map round 2 (Jimmy 2026-12-07)."),
 'J-IND-CSA': dict(holder_name='Gen. Christopher C. LaNeve', checked_date=T, verify_status='ACTING', verify_source_url='https://www.war.gov/Contact/Mailing-Addresses/',
   verify_note="group=bureau; added by Jimmy; war.gov Mailing Addresses page lists General Christopher C. LaNeve as Acting Army Chief of Staff. Round 2 (2026-12-07): the CSA seat is vacant per army.mil/leaders/csa; LaNeve (Vice Chief) is performing the duties. Nomination PN1509 (LaNeve to be CSA) received 2026-11-16, referred to SASC; no later action shown 2026-12-07 (https://www.congress.gov/nomination/119th-congress/1509). Start date left blank (exact date UNVERIFIED)."),
 'P05416': dict(start='2026-04-22', source_url='https://www.navy.mil/Leadership/Acting-Secretary-of-the-Navy', checked_date=T, verify_status='ACTING', verify_source_url='https://www.navy.mil/Leadership/Acting-Secretary-of-the-Navy',
   verify_note_append=" Round 2 (2026-12-07): start corrected to 2026-04-22 per navy.mil. Nominated to be Secretary of the Navy: PN1273-4, received 2026-09-14, reported 2026-12-01, Senate Executive Calendar No. 1064 (https://www.congress.gov/nomination/119th-congress/1273/4). 10 U.S.C. 8013(a)(2) seven-year rule: USNI 2026-12-02 says a waiver from both chambers is needed (retired Oct. 2021). Cao is also the Senate-confirmed Under Secretary (PN26-10) and acts as first assistant (5 U.S.C. 3345(b)). Military-map person id MIL-PER-HUNG-CAO links this seat and P05431's office."),
 'P05431': dict(holder_name='William Toti', start='2026-05-01', end='', source_url='https://www.navy.mil/DesktopModules/ArticleCS/Print.aspx?PortalId=1&ModuleId=4060&Article=4480124', checked_date=T, verify_status='PTDO',
   prior_holder_name='Hung Cao', verify_source_url='https://news.usni.org/2026/12/02/sasc-sends-cao-toti-breckenridge-nominations-to-full-senate',
   verify_note="PTDO (performing the duties of), not ACTING. verify_status set to the PTDO value on 2026-12-07 (was ACTING). Performing the duties since 2026-05-01 (Navy statement 2026-05-07; USNI 2026-05-04); USNI 2026-12-02 says he 'has performed the duties ... since May'. Wikipedia (not official) shows the PTDO ending 2026-09-15: sources disagree, UNVERIFIED. Not Senate-confirmed. Nominated Under Secretary: PN1273-22, received 2026-09-14, Senate Executive Calendar No. 1065 (https://www.congress.gov/nomination/119th-congress/1273/22). Formal incumbent of the office is Hung Cao (confirmed Oct. 2025, PN26-10), who is acting as SecNav (P05416); person id MIL-PER-HUNG-CAO. Seat is not vacant."),
}
out = [hdr]; seen = set()
for r in rows[1:]:
    k = r[ix['position_id']]
    if k in EDIT:
        e = dict(EDIT[k]); app = e.pop('verify_note_append', '')
        for c, v in e.items(): r[ix[c]] = v
        if app and app.strip() not in r[ix['verify_note']]: r[ix['verify_note']] = r[ix['verify_note']].rstrip() + ' ' + app.strip()
        seen.add(k)
    out.append(r)
assert seen == set(EDIT), set(EDIT) - seen
with open(PM + 'holders.csv', 'w', newline='', encoding='utf8') as f: csv.writer(f).writerows(out)
# positions.csv: title for P05066
rows = list(csv.reader(open(PM + 'positions.csv', newline='', encoding='utf8'))); h = rows[0]; ti = h.index('title'); pi = h.index('position_id')
for r in rows[1:]:
    if r[pi] == 'P05066' and '[Acting]' not in r[ti]: r[ti] = 'SECRETARY OF THE ARMY [Acting]'
with open(PM + 'positions.csv', 'w', newline='', encoding='utf8') as f: csv.writer(f).writerows(rows)
print('holders.csv and positions.csv updated; edited rows:', sorted(seen))
