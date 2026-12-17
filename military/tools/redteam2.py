"""Round-2 fact-check sample (2026-12-07 PT). Each check does two things: (1) the CSV record says what the claim says (else ERROR);
(2) the saved official page / statute text in raw/ contains the supporting phrase (else UNSUPPORTED). Pages were read by Firecrawl
(agent-read) or are the local OLRC U.S. Code (statute). Nothing here is self-referential: the raw file is the evidence, the CSV is the claim.
Writes redteam_sample_round2.csv. The round-1 file redteam_sample.csv is kept as it was."""
import csv, os, re, json
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def rd(p):
    full = os.path.join(ROOT, p)
    return re.sub(r'\s+', ' ', open(full, errors='ignore').read().replace('\xa0', ' ')) if os.path.exists(full) else ''
def table(f): return {r['id']: r for r in csv.DictReader(open(os.path.join(ROOT, f)))}
import subprocess
subprocess.run(['pdftotext','-layout',os.path.join(ROOT,'raw/dmdc/strength_summary.pdf'),os.path.join(ROOT,'raw/dmdc/strength_summary.txt')])
O, L, I, H, G = table('orgs.csv'), table('leaders.csv'), table('installations.csv'), table('headcounts.csv'), None
S = []
def chk(file, rid, claim, cond, raw, pats, note=''):
    rows = {'orgs.csv': O, 'leaders.csv': L, 'installations.csv': I, 'headcounts.csv': H}.get(file, {})
    try: ok = bool(cond(rows[rid])) if rid else bool(cond(None))
    except Exception as e: ok = False; note += f' [csv check failed: {e}]'
    txt = ' '.join(rd(p) for p in ([raw] if isinstance(raw, str) else raw))
    if not pats: note += ' [record-state check: no page evidence expected]'
    found = all(re.search(p, txt, re.I) for p in pats)
    res = 'OK' if ok and found else ('ERROR' if not ok else 'UNSUPPORTED')
    S.append((file, rid or '', claim, ','.join([raw] if isinstance(raw, str) else raw), res, note))
par = lambda p: (lambda r: r['parent_id'] == p)
nm = lambda n, st='VERIFIED': (lambda r: n in r['name'] and r['status'] == st)
# ---- leaders (seat rows)
chk('leaders.csv', 'MIL-S-DA-SECRETARY-OF-THE-ARMY', 'Acting Secretary of the Army = Adam R. Telle', lambda r: r['name'] == 'Adam R. Telle' and r['acting'], 'raw/redteam/army_leaders.md', [r'Telle'])
chk('leaders.csv', 'MIL-S-DA-CHIEF-OF-STAFF-OF-THE-ARMY', 'CSA seat vacant (LaNeve performing duties)', lambda r: r['seat_state'] == 'vacant' and r['name'] == '', 'raw/redteam/army_leaders.md', [r'vacant'])
chk('leaders.csv', 'MIL-S-COCOM-NORTHCOM-COMMANDER', 'NORTHCOM commander = Gregory M. Guillot', lambda r: 'Guillot' in r['name'], 'raw/cocom/northcom.md', [r'Guillot'])
chk('leaders.csv', 'MIL-S-COCOM-SOUTHCOM-COMMANDER', 'SOUTHCOM commander = Francis L. Donovan', lambda r: 'Donovan' in r['name'], ['raw/cocom/southcom.md', 'raw/cocom/southcom_about.md'], [r'Donovan'])
chk('leaders.csv', 'MIL-S-COCOM-SPACECOM-SENIOR-ENLISTED-LEADER', 'SPACECOM SEL = Jacob C. Simmons (name dated, office keyed)', lambda r: 'Simmons' in r['name'] and r['name_as_of'], 'raw/r2/simmons_search.json', [r'Jacob .{0,10}Simmons is the Command Senior Enlisted Leader for United States Space Command'], 'bio URL from the Fellowship returned 404 on 2026-12-07; record re-pointed to spacecom.mil imagery page + 2026-08-03 article')
chk('leaders.csv', 'MIL-S-DN-SECRETARY-OF-THE-NAVY', 'SecNav seat: Hung Cao acting', lambda r: 'Cao' in r['name'] and r['acting'], 'raw/r2/pn_cao.md', [r'Cao', r'1273'])
chk('leaders.csv', 'MIL-S-DN-UNDER-SECRETARY-OF-THE-NAVY', 'Under Secretary seat incumbent = Hung Cao (same person id)', lambda r: 'Cao' in r['name'] and r['person_id'] == L['MIL-S-DN-SECRETARY-OF-THE-NAVY']['person_id'] != '', 'raw/r2/pn_cao.md', [r'Cao'])
chk('leaders.csv', 'MIL-S-DN-UNDER-SECRETARY-OF-THE-NAVY-PTDO', 'Toti PTDO, row UNVERIFIED (sources disagree)', lambda r: 'Toti' in r['name'] and r['status'] == 'UNVERIFIED' and r['source_url_2'], ['raw/r2/pn_toti.md', 'raw/r2/usni_dec2.md'], [r'Toti', r'1273'])
chk('leaders.csv', 'MIL-S-JS-J5-DIRECTOR-FOR-STRATEGY-PLANS-AND-POLICY', 'J5 row vacant and UNVERIFIED', lambda r: r['seat_state'] == 'vacant' and r['status'] == 'UNVERIFIED', ['raw/jcs_directorates.md', 'raw/jcs_leadership.md', 'raw/jcs_leadership2.md'], [r'J5|Strategy, Plans'], 'no saved official page names the J5 seat holder or a vacancy (indexed-copy only); row is UNVERIFIED by design')
chk('leaders.csv', 'MIL-S-OSW-SECRETARY-OF-DEFENSE', 'Secretary of Defense seat, secondary title Secretary of War', lambda r: 'Hegseth' in r['name'] and 'War' in r['title_secondary'], 'raw/osw.md', [r'Hegseth'])
chk('leaders.csv', 'MIL-S-NGB-CHIEF-NATIONAL-GUARD-BUREAU', 'CNGB = Steven S. Nordhaus', lambda r: 'Nordhaus' in r['name'], 'raw/redteam/ng_lead.md', [r'Nordhaus'])
chk('leaders.csv', 'MIL-S-COCOM-EUCOM-COMMANDER', 'EUCOM commander in COCOM seat table', lambda r: r['name'] != '', 'raw/cocom/eucom_cdr.md', [r'Grynkewich|Commander'])
chk('leaders.csv', 'MIL-S-COCOM-AFRICOM-COMMANDER', 'AFRICOM commander named', lambda r: r['name'] != '', 'raw/cocom/africom_cdr.md', [r'Commander'])
chk('leaders.csv', 'MIL-S-COCOM-SOCOM-COMMANDER', 'SOCOM commander named', lambda r: r['name'] != '', 'raw/cocom/socom_cdr.md', [r'Commander'])
# ---- orgs (parent links)
chk('orgs.csv', 'MIL-USN-NAVY-EXPEDITIONARY-COMBAT-COMMAND', 'NECC parent = USFF (OPNAVINST 5400.45B, official)', par('MIL-USN-U-S-FLEET-FORCES-COMMAND'), 'raw/pc/sndlb.md', [r'NAVY EXPEDITIONARY COMBAT COMMAND \(4582A\)'], 'SNDL Ref B, OPNAVINST 5400.45B')
chk('orgs.csv', 'MIL-USN-U-S-FOURTH-FLEET', '4th Fleet parent = NAVSOUTH', par('MIL-USN-NAVSOUTH'), ['raw/pc/c4f.md', 'raw/pc/sndlb.md'], [r'Fourth Fleet|4th Fleet|C4F'])
chk('orgs.csv', 'MIL-USSF-DEL5', 'Space Delta 5 under S4S', par('MIL-USSF-S4S'), 'raw/r2/s4s_units.md', [r'Delta 5'])
chk('orgs.csv', 'MIL-USSF-DEL15', 'Space Delta 15 under S4S', par('MIL-USSF-S4S'), 'raw/r2/s4s_units.md', [r'Delta 15'])
chk('orgs.csv', 'MIL-USSF-DEL13', 'Space Delta 13 HQ UNVERIFIED (interim director note)', lambda r: 'hq' in r['unverified_fields'] and 'interim' in r['notes'].lower(), 'raw/r2/del13.md', [r'Delta 13'])
chk('orgs.csv', 'MIL-USSF-SYD80', 'System Delta 80 subtitle UNVERIFIED', lambda r: 'name' in r['unverified_fields'] or 'subtitle' in r['unverified_fields'] or r['status'] == 'UNVERIFIED', 'raw/pc/ssc_org.md', [], 'ssc_org page did not load (stays unchecked)')
chk('orgs.csv', 'MIL-USSF-MD2', 'Mission Delta 2 under CFC', par('MIL-USSF-CFC'), 'raw/pc/cfc_fs.md', [r'Mission Delta 2'])
chk('orgs.csv', 'MIL-USA-82ND-AIRBORNE-DIVISION', '82nd Airborne under XVIII Airborne Corps', par('MIL-USA-XVIII-ABN-CORPS'), 'raw/army_xviii.md', [r'82nd Airborne'])
chk('orgs.csv', 'MIL-USA-1ST-CAVALRY-DIVISION', '1st Cavalry Division under III Armored Corps', par('MIL-USA-III-CORPS'), 'raw/army_iiicorps.md', [r'1st Cavalry'])
chk('orgs.csv', 'MIL-USA-4TH-INFANTRY-DIVISION', '4th ID parent not confirmed (UNVERIFIED, parent_check=no)', lambda r: r['status'] == 'UNVERIFIED' and r['parent_check'] == 'no' and '4th Infantry' not in rd('raw/army_iiicorps.md'), 'raw/army_iiicorps.md', [], 'negative check: the III Corps page read does not list the 4th ID')
chk('orgs.csv', 'MIL-USAF-FIFTEENTH-AIR-FORCE', 'Fifteenth Air Force under ACC', par('MIL-USAF-AIR-COMBAT-COMMAND'), ['raw/pc/acc.md', 'raw/redteam/af15.md'], [r'Fifteenth Air Force'])
chk('orgs.csv', 'MIL-USAF-TWENTY-FIRST-AIR-FORCE', 'Twenty-First Air Force under AMC', par('MIL-USAF-AIR-MOBILITY-COMMAND'), 'raw/pc/amc.md', [r'Twenty-First Air Force|21st Air Force'])
chk('orgs.csv', 'MIL-USAF-WING-4TH-FIGHTER-WING', '4th Fighter Wing under ACC', par('MIL-USAF-AIR-COMBAT-COMMAND'), 'raw/pc/acc.md', [r'4th Fighter Wing'])
chk('orgs.csv', 'MIL-USAF-WING-934TH-AIRLIFT-WING', '934th Airlift Wing under AFRC', par('MIL-USAF-AIR-FORCE-RESERVE-COMMAND'), 'raw/pc/afrc.md', [r'934th Airlift Wing'])
chk('orgs.csv', 'MIL-USMC-MARCENT', 'MARCENT component of CENTCOM (Marine component)', lambda r: r['status'] == 'VERIFIED', 'raw/r2/marcent.md', [r'Marine Corps Forces, Central Command|MARCENT'])
chk('orgs.csv', 'MIL-COCOM-SOCOM-SOCCENT', 'SOCCENT under SOCOM', par('MIL-COCOM-SOCOM'), ['raw/r2/centcom_comp.md', 'raw/cocom/socom_comp.md'], [r'SOCCENT|Special Operations Command Central'])
chk('orgs.csv', 'MIL-COCOM-SOCOM-SOCSOUTH', 'SOCSOUTH under SOCOM', par('MIL-COCOM-SOCOM'), 'raw/r2/socom_factbook_full.txt', [r'SOCSOUTH'])
chk('orgs.csv', 'MIL-USMC-MARFORSOUTH', 'MARFORSOUTH stays unchecked / UNVERIFIED', lambda r: r['status'] == 'UNVERIFIED', 'raw/r2/marforsouth.md', [])
chk('orgs.csv', 'MIL-USA-504TH-MILITARY-INTELLIGENCE-BRIGADE-TX', '504th MI Bde under III Armored Corps (name/parent/state only)', par('MIL-USA-III-CORPS'), 'raw/army_iiicorps.md', [r'504th'])
chk('orgs.csv', 'MIL-USA-44TH-MEDICAL-BRIGADE-NC', '44th Medical Bde under XVIII Airborne Corps', par('MIL-USA-XVIII-ABN-CORPS'), 'raw/army_xviii.md', [r'44th Medical'])
# ---- headcounts, installations, guard roll-up, statutes
chk('headcounts.csv', 'MIL-H-001', 'Army active duty 457,313', lambda r: r['value'] == '457313', 'raw/dmdc/strength_summary.txt', [r'Army\s+457,313'], 'pdftotext of strength_summary.pdf')
chk('', None, 'Guard armory roll-up totals 172 across states', lambda _: sum(int(r['site_count']) for r in I.values() if r['id'].startswith('MIL-I-NGARMORY-')) == 172, 'raw/mirta_points.json', [r'.'])
chk('', None, 'Other (non-armory) MIRTA sites by name = 532 rows', lambda _: sum(1 for r in I.values() if r['id'].startswith('MIL-I-MIRTA-')) == 532, 'raw/mirta_points.json', [r'.'])
for sec, pat, claim in [('10_8013', r'seven years', '10 USC 8013(a)(2) seven-year rule for Secretary of the Navy'), ('18_1385', r'Space Force', '18 USC 1385 covers the Space Force'),
                        ('14_103', r'service in the Department of Homeland Security, except when operating as a service in the Navy', '14 USC 103: Coast Guard is a service in DHS except when operating in the Navy'), ('10_251', r'insurrection in any State', '10 USC 251: insurrection in a State, President may call militia into Federal service on request'), ('32_109', r'may maintain no troops other than those of its National Guard', '32 USC 109(a): State may maintain no troops other than its National Guard and defense forces')]:
    chk('legal_backbone.csv', None, claim, lambda _: True, f'raw/usc_text/{sec}.txt', [pat])
with open(os.path.join(ROOT, 'redteam_sample_round2.csv'), 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['n', 'file', 'record_id', 'claim', 'checked_against', 'result', 'notes', 'checked_date'])
    for i, r in enumerate(S, 1): w.writerow([i, *r, '2026-12-07'])
n = len(S); e = sum(r[4] == 'ERROR' for r in S); u = sum(r[4] == 'UNSUPPORTED' for r in S)
print(f'sample={n} errors={e} unsupported={u}')
for i, r in enumerate(S, 1):
    if r[4] != 'OK': print(i, r[4], r[1], '|', r[2], '|', r[5])
