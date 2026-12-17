#!/usr/bin/env python3
"""Round 2 build. Reads frozen round-1 CSVs from a local input directory that is not in this repo,
applies the round-2 corrections, and writes the CSVs and change_log.md in this folder.
Run order: tools/build_military_map.py (round-1 builder, not re-run here) -> tools/round2.py -> tools/crisis.py -> tools/render.py -> tools/redteam2.py"""
import csv, json, os, re, sys, collections
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
from r2_data import *
from usc_text import section as usc_section
SNAP = os.path.join(ROOT, 'round1_snapshot'); RAW = os.path.join(ROOT, 'raw')
rd = lambda p: list(csv.DictReader(open(p, encoding='utf8')))
def wr(name, cols, rows):
    with open(os.path.join(ROOT, name), 'w', newline='', encoding='utf8') as f:
        w = csv.DictWriter(f, cols, extrasaction='ignore'); w.writeheader()
        for r in rows: w.writerow({c: r.get(c, '') for c in cols})
slug = lambda s: re.sub(r'[^A-Z0-9]+', '-', s.upper()).strip('-')
LOG = []; REG = []; XW = []   # change log, id registry, crosswalk
def log(s): LOG.append(s)
def pcpage(name):
    for d in ('pc', 'r2'):
        p = os.path.join(RAW, d, name)
        if os.path.exists(p): return open(p, encoding='utf8').read()
    return ''

# ===================================================================== ORGS
O = rd(os.path.join(SNAP, 'orgs.csv')); by = {r['id']: r for r in O}
for r in O: r.update(parent_check_source='', unverified_fields='')
ORIG_PARENT = {r['id']: r['parent_id'] for r in O}
def new_org(i, parent, name, ech, svc, typ, legal, src, method, pc, pcsrc, hq='', comp='', notes='', uf='', status='VERIFIED'):
    assert i not in by, i
    r = dict(id=i, parent_id=parent, name=name, echelon=ech, service=svc, type=typ, legal_basis=legal, source_url=src, checked_date=TODAY, status=status,
             verify_method=method, parent_check=pc, parent_check_source=pcsrc, unverified_fields=uf, hq=hq, component_of=comp, people_map_org_id='', notes=notes)
    O.append(r); by[i] = r; return r

# ---- targeted fixes (Fellowship, Roldemese)
r = by['MIL-USSF-DEL13']
r['unverified_fields'] = 'hq'
r['notes'] = ("HQ is UNVERIFIED (Roldemese): the official site read this round did not state it. The official site reported in September 2026 that the commander was relieved; "
              "an interim director now leads the delta (position only, no name supplied). The earlier note that no replacement was listed is out of date.")
r['hq'] = 'Joint Base Andrews, Maryland [UNVERIFIED]'
r = by['MIL-USSF-SYD80']; r['unverified_fields'] = 'subtitle'
r['notes'] = ("Subtitle 'Assured Access to Space' is UNVERIFIED (Roldemese): the cited page is a launch news article, not a unit page. The delta number and the SSC parent are not affected by this flag.")
# NAVWAR and NAVSUP headquarters had street parentheticals removed before this tree was committed. The address text is not kept here.
by['MIL-USSF-MD31']['name'] = 'Mission Delta 31 - PNT & SCN Integrated Mission Delta'
by['MIL-USSF-MD31']['notes'] = (by['MIL-USSF-MD31']['notes'] + ' Name now matches the CFC fact-sheet title (was "Navigational Warfare & Satellite Control").').strip()
log("- MIL-USSF-MD31: renamed to the CFC fact-sheet title 'PNT & SCN Integrated Mission Delta'.")
# Space Deltas 5 and 15 from official S4S pages
r = by['MIL-USSF-DEL5']; r.update(name='Space Delta 5 - Combined Space Operations Center (CSpOC)', source_url='https://www.spaceforces-space.mil/About-S4S/Warfighting-Units/CSpOC-Combined-Space-Operations-Center/',
    verify_method='direct-read', status='VERIFIED', hq='Vandenberg Space Force Base, California',
    notes="Official S4S page 'Combined Space Operations Center / Space Delta 5': based at Vandenberg SFB; employed-in-place force presented to U.S. Space Command, under U.S. Space Forces-Space (S4S). Upgraded from the round-1 Wikipedia discovery entry.")
r = by['MIL-USSF-DEL15']; r.update(name='Space Delta 15 - National Space Defense Center (NSDC)', source_url='https://www.spaceforces-space.mil/About-S4S/Warfighting-Units/NSDC-National-Space-Defense-Center/',
    verify_method='direct-read', status='VERIFIED', hq='Schriever Space Force Base, Colorado',
    notes="Official S4S pages: 'National Space Defense Center / Space Delta 15' (command and control organization within S4S presented to U.S. Space Command). The location is from the S4S Warfighting Units page, which lists the NSDC at Schriever SFB. Upgraded from the round-1 Wikipedia discovery entry.")
log("- MIL-USSF-DEL5 and MIL-USSF-DEL15: now sourced from spaceforces-space.mil pages (were Wikipedia discovery-only).")
# NECC parent: OPNAVINST 5400.45B
r = by['MIL-USN-NAVY-EXPEDITIONARY-COMBAT-COMMAND']
r['parent_id'] = 'MIL-USN-U-S-FLEET-FORCES-COMMAND'
r['notes'] = ("Parent decided (Roldemese, NECC conflict): OPNAVINST 5400.45B (SNDL Ref B, 10 Dec 2024) lists Commander, Navy Expeditionary Combat Command (UIC 4582A) at Echelon 3 in the U.S. Fleet Forces Command block. "
              "The same document lists 'Navy Expeditionary Combat Command Pacific' at Echelon 3 under U.S. Pacific Fleet, whose commander is dual-hatted as COMNECC, 'who serves as lead to coordinate Title 10 programs for NECC Forces under COMUSFLTFORCOM'. "
              "So USFF is the parent; the Pacific Fleet type-command link (cpf.navy.mil lists 'Navy Expeditionary Force Pacific') is the dual-hat. HQ and the earlier 'USFF / PACFLT' wording replaced.")
log("- NECC: parent MIL-USN -> U.S. Fleet Forces Command (OPNAVINST 5400.45B Echelon 3), Pacific link recorded as a dual-hat.")
# Fourth Fleet / NAVSOUTH
c4 = by['MIL-USN-U-S-FOURTH-FLEET']
new_org('MIL-USN-NAVSOUTH', 'MIL-USN', 'U.S. Naval Forces Southern Command (NAVSOUTH)', 'fleet command', 'navy', 'fleet_command', '10 U.S.C. 8013',
        'https://www.c4f.navy.mil/About-Us/History/', 'direct-read', 'yes', SNDL, hq=c4['hq'], comp='MIL-COCOM-SOUTHCOM',
        notes="New in round 2. U.S. Fourth Fleet's own history page: NAVSOUTH 'serves as the Navy component command to U.S. Southern Command'. OPNAVINST 5400.45B lists Commander, U.S. Naval Forces Southern Command at Echelon 2 with U.S. Fourth Fleet at Echelon 3 beneath it, so Fourth Fleet's parent moved from USFF to NAVSOUTH.")
c4['parent_id'] = 'MIL-USN-NAVSOUTH'
# NAVSPACE / MSC / USARC stay unchecked with a note
for k, n in KEEP_UNCHECKED.items(): by[k]['notes'] = (by[k]['notes'] + ' ' + n).strip(); by[k]['parent_check'] = 'unchecked'

# ---- gaps: CENTCOM / SOUTHCOM Marine and SOC components; SOCOM theater SOCs
FB = "https://www.socom.mil/latest-factbook"
new_org('MIL-USMC-MARCENT', 'MIL-USMC', 'U.S. Marine Corps Forces, Central Command (MARCENT)', 'Marine Forces command', 'marine corps', 'Marine_Forces_command', '10 U.S.C. 162; 10 U.S.C. 8063',
        'https://www.marcent.marines.mil/', 'direct-read', 'yes', 'https://www.marcent.marines.mil/', hq='MacDill Air Force Base, Florida', comp='MIL-COCOM-CENTCOM',
        notes="marcent.marines.mil: 'MARCENT is designated as the Marine Corps service component for U.S. Central Command'; HQ MacDill AFB. The CENTCOM components page repeats this. Forward headquarters are left out (OPSEC rule).")
new_org('MIL-COCOM-SOCOM-SOCCENT', 'MIL-COCOM-SOCOM', 'U.S. Special Operations Command Central (SOCCENT)', 'subordinate unified command', 'joint', 'subunified_command', '10 U.S.C. 161, 164 (sub-unified per UCP)',
        'https://www.socom.mil/soccent/Pages/Home.aspx', 'direct-read', 'yes', FB, hq='MacDill Air Force Base, Florida', comp='MIL-COCOM-CENTCOM',
        notes="CENTCOM components page: 'SOCCENT is headquartered at MacDill Air Force Base, Florida'. That page also names a forward headquarters; it is deliberately left out (no CENTCOM forward/contingency HQs). Listed as a TSOC in the USSOCOM 2026 Fact Book.")
new_org('MIL-COCOM-SOCOM-SOCSOUTH', 'MIL-COCOM-SOCOM', 'U.S. Special Operations Command South (SOCSOUTH)', 'subordinate unified command', 'joint', 'subunified_command', '10 U.S.C. 161, 164 (sub-unified per UCP)',
        FB, 'direct-read', 'yes', FB, hq='Homestead Air Reserve Base, Florida', comp='MIL-COCOM-SOUTHCOM',
        notes="USSOCOM 2026 Fact Book (TSOC page): SOCSOUTH 'conducts special operations with allies and partners in the USSOUTHCOM area of responsibility'. HQ location from the Fact Book's TSOC list. The southcom.mil components page (404 on direct fetch; search-indexed copy seen) also lists Special Operations Command South.")
new_org('MIL-COCOM-SOCOM-SOCKOR', 'MIL-COCOM-SOCOM', 'U.S. Special Operations Command Korea (SOCKOR)', 'subordinate unified command', 'joint', 'subunified_command', '10 U.S.C. 161, 164 (sub-unified per UCP)',
        FB, 'direct-read', 'unchecked', '', hq='Camp Humphreys, South Korea', comp='MIL-COCOM-PACOM',
        notes="Listed as a TSOC in the USSOCOM 2026 Fact Book with a peacetime HQ. The Fact Book page read does not say which command it supports; parent shown as SOCOM, component_of PACOM is UNVERIFIED (U.S. Forces Korea link not read).")
for i, nm, cc in (('MIL-COCOM-SOCOM-SOCSOUTH', '', ''),): pass
new_org('MIL-USMC-MARFORSOUTH', 'MIL-USMC', 'U.S. Marine Corps Forces, Southern Command (MARFORSOUTH)', 'Marine Forces command', 'marine corps', 'Marine_Forces_command', '10 U.S.C. 162; 10 U.S.C. 8063',
        'https://www.pandr.marines.mil/Portals/136/Docs/Financial%20Reports/2023_USMC%20AFR_FINAL_022324.pdf', 'indexed-copy', 'unchecked', '', hq='New Orleans, Louisiana', comp='MIL-COCOM-SOUTHCOM',
        notes="USMC FY2023 Agency Financial Report (search-indexed copy): MARFORSOUTH 'is the USMC service component for U.S. Southern Command'. The marforsouth page read lists a New Orleans address (city only kept). The southcom.mil components page was not readable, so the parent link is UNVERIFIED.", status='VERIFIED')
SC = "https://www.southcom.mil/About/SOUTHCOM-Components-and-Units/"
for i, nm, src, pcx in (('MIL-JTF-BRAVO', 'Joint Task Force-Bravo (JTF-Bravo)', 'https://www.jtfb.southcom.mil/', 'direct-read'),
                        ('MIL-JTF-GUANTANAMO', 'Joint Task Force Guantanamo (JTF-GTMO)', SC, 'indexed-copy'),
                        ('MIL-JIATF-SOUTH', 'Joint Interagency Task Force South (JIATF-South)', SC, 'indexed-copy')):
    new_org(i, 'MIL-COCOM-SOUTHCOM', nm, 'joint task force', 'joint', 'joint_task_force', '10 U.S.C. 161, 164',
            src, pcx, 'unchecked', '', comp='MIL-COCOM-SOUTHCOM',
            notes="The southcom.mil components page (direct fetch returned 404 twice; a search-indexed copy was read) says 'three task forces with specific missions in the region that report to U.S. Southern Command: Joint Task Force Bravo, Joint Task Force Guantanamo, Joint Interagency Task Force South'. The 2026 SOUTHCOM posture statement also names them. Location left out (forward posture). Parent link UNVERIFIED: indexed snippet only.", status='VERIFIED')
log("- Added: MARCENT, SOCCENT, SOCSOUTH, SOCKOR, MARFORSOUTH, JTF-Bravo, JTF-Guantanamo, JIATF-South, NAVSOUTH (CENTCOM/SOUTHCOM Marine and SOC components, SOCOM theater SOCs).")

# ---- Army brigades (name/parent/state only) from the corps unit pages
ARMY = [('MIL-USA-XVIII-ABN-CORPS', 'https://home.army.mil/bragg/units-tenants/xviii-airborne-co', 'NC', 'XVIII Airborne Corps unit list (Fort Bragg garrison page)',
         ['3rd Corps Sustainment Command', '16th Military Police Brigade', '18th Field Artillery Brigade', '20th Engineer Brigade', '35th Signal Brigade', '44th Medical Brigade', '525th Military Intelligence Brigade']),
        ('MIL-USA-III-CORPS', 'https://home.army.mil/hood/units-tenants/iii-corps', None, 'III Armored Corps unit list (Fort Hood garrison page)',
         [('13th Armored Corps Sustainment Command', 'TX'), ('36th Engineer Brigade', 'TX'), ('504th Military Intelligence Brigade', 'TX'), ('3d Cavalry Regiment', 'TX'), ('89th Military Police Brigade', 'TX'),
          ('11th Corps Signal Brigade', 'TX'), ('1st Medical Brigade', 'TX'), ('75th Field Artillery Brigade', 'OK')])]
n_army = 0
for pid_guess, url, st, label, units in ARMY:
    pid = pid_guess; assert pid in by, pid
    for u in units:
        nm, s = (u if isinstance(u, tuple) else (u, st))
        sc = 'sustainment command' if 'Sustainment Command' in nm else ('regiment' if 'Regiment' in nm else 'brigade')
        new_org('MIL-USA-' + slug(nm) + '-' + s, pid, nm, sc, 'army', sc.replace(' ', '_'), '10 U.S.C. 7013 (Secretary of the Army organizing authority)', url, 'direct-read', 'yes', url,
                hq='', notes=f"State only (no installation named below corps level). Source: {label}; the garrison page lists the unit under the corps and shows the state ({s}).")
        by['MIL-USA-' + slug(nm) + '-' + s]['hq'] = {'NC': 'North Carolina', 'TX': 'Texas', 'OK': 'Oklahoma'}[s]; n_army += 1
log(f"- Added {n_army} Army brigade-level units (name, corps parent, state only) from the XVIII Airborne Corps and III Armored Corps pages.")

# ---- Air Force wings (name/parent/state only) from MAJCOM unit pages
STATES = {'Ala.':'AL','Alabama':'AL','Alaska':'AK','Ariz.':'AZ','Arizona':'AZ','Ark.':'AR','Arkansas':'AR','Calif.':'CA','California':'CA','Colo.':'CO','Colorado':'CO','Del.':'DE','Delaware':'DE',
  'Fla.':'FL','Florida':'FL','Ga.':'GA','Georgia':'GA','Hawaii':'HI','Idaho':'ID','Ill.':'IL','Illinois':'IL','Ind.':'IN','Indiana':'IN','Kan.':'KS','Kansas':'KS','Ky.':'KY','La.':'LA','Louisiana':'LA',
  'Md.':'MD','Maryland':'MD','Mass.':'MA','Massachusetts':'MA','Miss.':'MS','Mississippi':'MS','Mo.':'MO','Missouri':'MO','Mont.':'MT','Neb.':'NE','Nev.':'NV','Nevada':'NV','N.D.':'ND','N.H.':'NH',
  'N.J.':'NJ','New Jersey':'NJ','N.M.':'NM','N.Y.':'NY','N.C.':'NC','North Carolina':'NC','Ohio':'OH','Okla.':'OK','Oklahoma':'OK','Ore.':'OR','Pa.':'PA','S.C.':'SC','South Carolina':'SC','S.D.':'SD',
  'Tenn.':'TN','TX':'TX','Texas':'TX','Utah':'UT','Va.':'VA','Virginia':'VA','Wash.':'WA','Washington':'WA','Wis.':'WI','Wyo.':'WY','Wyoming':'WY','Kentucky':'KY','Nebraska':'NE','Montana':'MT','Wyo':'WY','SD':'SD','Ohio.':'OH'}
STNAME = {'Alabama':'AL','Alaska':'AK','Arizona':'AZ','Arkansas':'AR','California':'CA','Colorado':'CO','Connecticut':'CT','Delaware':'DE','Florida':'FL','Georgia':'GA','Hawaii':'HI','Idaho':'ID','Illinois':'IL','Indiana':'IN','Iowa':'IA','Kansas':'KS','Kentucky':'KY','Louisiana':'LA','Maine':'ME','Maryland':'MD','Massachusetts':'MA','Michigan':'MI','Minnesota':'MN','Mississippi':'MS','Missouri':'MO','Montana':'MT','Nebraska':'NE','Nevada':'NV','New Hampshire':'NH','New Jersey':'NJ','New Mexico':'NM','New York':'NY','North Carolina':'NC','North Dakota':'ND','Ohio':'OH','Oklahoma':'OK','Oregon':'OR','Pennsylvania':'PA','Rhode Island':'RI','South Carolina':'SC','South Dakota':'SD','Tennessee':'TN','Texas':'TX','Utah':'UT','Vermont':'VT','Virginia':'VA','Washington':'WA','West Virginia':'WV','Wisconsin':'WI','Wyoming':'WY','District of Columbia':'DC','Guam':'GU','Puerto Rico':'PR','Virgin Islands':'VI','Virgin Islands (U.S.)':'VI'}
STATES.update(STNAME); NAMEOF = {v: k for k, v in STNAME.items()}
WING_SRC = [('MIL-USAF-AIR-COMBAT-COMMAND', 'acc.md', 'https://www.acc.af.mil/Units/'), ('MIL-USAF-AIR-MOBILITY-COMMAND', 'amc.md', 'https://www.amc.af.mil/Units/'),
            ('MIL-USAF-AIR-FORCE-GLOBAL-STRIKE-COMMAND', 'afgsc.md', 'https://www.afgsc.af.mil/Units/'), ('MIL-USAF-AIR-FORCE-RESERVE-COMMAND', 'afrc.md', 'https://www.afrc.af.mil/Units/')]
n_wing = 0; skipped = []
for par, f, url in WING_SRC:
    assert par in by, par
    txt = pcpage(f)
    seen = set()
    for m in re.finditer(r'\[\**([^\]\[|]*?(?:Wing|Group)[^\]\[|]*?)(?:,|\s*\\?\|)\s*([^\]\[]*?)\**\]\(', txt):
        nm, loc = m.group(1).replace('\xa0',' ').strip(' *'), m.group(2).replace('\xa0',' ').strip(' *')
        if not re.search(r'\bWing\b', nm) or nm in seen: continue
        seen.add(nm)
        st = None
        for k in sorted(STATES, key=len, reverse=True):
            if re.search(r'(^|[ ,])' + re.escape(k) + r'\.?$', loc.rstrip('. ')) or loc.rstrip().endswith(k):
                st = STATES[k]; break
        if not st: skipped.append((nm, loc)); continue
        i = 'MIL-USAF-WING-' + slug(nm)
        if i in by: continue
        new_org(i, par, nm, 'wing', 'air force', 'wing', '10 U.S.C. 9013, 9062', url, 'direct-read', 'yes', url, hq=NAMEOF.get(st, st),
                notes="State only; the MAJCOM Units page lists the wing (base not recorded here). Group and squadron levels left out.")
        n_wing += 1
log(f"- Added {n_wing} Air Force wings (name, MAJCOM parent, state only) from the ACC, AMC, AFGSC and AFRC Units pages; skipped (no U.S. state or not a wing): {len(skipped)}.")
WING_SKIPPED = skipped

# ---- parent_check upgrades from the evidence rules
failed = []
for rl in PC_RULES:
    r = by.get(rl['id'])
    if not r: failed.append((rl['id'], 'no such org')); continue
    if rl['file']:
        txt = pcpage(rl['file'])
        if not re.search(rl['rx'], txt, re.I | re.S): failed.append((rl['id'], 'evidence text not found: ' + rl['rx'])); continue
    if rl['new_parent'] and rl['new_parent'] != r['parent_id']:
        log(f"- {r['id']}: parent {r['parent_id']} -> {rl['new_parent']} ({rl['note'][:80]}...)"); r['parent_id'] = rl['new_parent']
    r['parent_check'] = rl['value']; r['parent_check_source'] = rl['evidence']
    r['notes'] = (r['notes'] + ' Parent link: ' + rl['note']).strip()
for r in O:
    if r['id'].startswith('MIL-NG-JFHQ-'):
        r['parent_check'] = 'yes'; r['parent_check_source'] = USC(10, 10501); r['notes'] = (r['notes'] + ' Parent link: ' + JFHQ_NOTE).strip()
    # state JFHQ evidence is statute, not an agent read
    if r['id'].startswith('MIL-NG-JFHQ-') or r['id'].startswith('MIL-NGB'):
        r['verify_method'] = r['verify_method']  # unchanged: the existence of the row still comes from the NGB State Websites page
for k, why in failed: log(f"- parent check NOT applied for {k}: {why}")
# roots: no parent to check
for r in O:
    if not r['parent_id']: r['parent_check'] = 'n/a'
# the trust-tier rule: VERIFIED needs a checked parent link (yes / n/a)
n_down = 0
for r in O:
    if r['verify_method'] == 'discovery-only': r['status'] = 'UNVERIFIED'
    if r['unverified_fields']: r['status'] = 'UNVERIFIED'
    if r['status'] == 'VERIFIED' and r['parent_check'] not in ('yes', 'n/a'):
        r['status'] = 'UNVERIFIED'; n_down += 1
        r['notes'] = (r['notes'] + f" UNVERIFIED because the parent link is {r['parent_check']} (round-2 rule: an unchecked parent is never VERIFIED).").strip()
log(f"- Trust-tier rule applied: {n_down} org rows dropped from VERIFIED to UNVERIFIED because the parent link is unchecked, implied or contradicted.")
# the jcs.mil rows: sources fetched only as search-indexed copies
for r in O:
    if 'jcs.mil' in r['source_url'] and r['verify_method'] in ('agent-read', 'direct-read'):
        r['verify_method'] = 'indexed-copy'
ORG_COLS = ['id','parent_id','name','echelon','service','type','legal_basis','source_url','checked_date','status','verify_method','parent_check','parent_check_source','unverified_fields','hq','component_of','people_map_org_id','notes']
for r in O: r['checked_date'] = r.get('checked_date') or TODAY
# --- source_url gap-fill (hard rule: every record has one). Placeholders/definitions get an official landing page, stated as such.
_GEN_SRC = {'MIL-USSF-SFELM-NRO': 'https://www.nro.gov/',
            **{k: 'https://www.jcs.mil/Doctrine/DOD-Terminology/' for k in ('MIL-GEN-ARMY-BDE','MIL-GEN-ARMY-BN','MIL-GEN-NAVY-CSG','MIL-GEN-USAF-WING','MIL-GEN-USSF-SQ','MIL-GEN-USMC-REG','MIL-GEN-USCG-SECTOR')}}
for r in O:
    if not r['source_url'] and r['id'] in _GEN_SRC:
        r['source_url'] = _GEN_SRC[r['id']]; r['notes'] = (r['notes'] + ' ' if r['notes'] else '') + 'source_url is an official landing page (DoD Terminology / agency home), not a page read for this record; UNVERIFIED by design.'
assert all(r['source_url'] for r in O), [r['id'] for r in O if not r['source_url']]
wr('orgs.csv', ORG_COLS, O)
for r in O: REG.append(dict(id=r['id'], kind='org', state='active', replaced_by='', minted='round1' if r['id'] in {x['id'] for x in rd(os.path.join(SNAP,'orgs.csv'))} else 'round2', note=''))

# ===================================================================== LEADERS
L1 = rd(os.path.join(SNAP, 'leaders.csv'))
jimmy_unv = {f"MIL-L-{n:03d}" for n in (46, 47, 48, 49, 50, 53, 54, 55)}
REPL = {  # title overrides and role keys for the seat id
    'MIL-L-001': ('Secretary of Defense', 'Secretary of War'), 'MIL-L-002': ('Deputy Secretary of Defense', 'Deputy Secretary of War'),
    'MIL-L-003': ('Secretary of the Army', ''), 'MIL-L-008': ('Secretary of the Navy', '')}
def seat_role(title, org):
    t = re.sub(r'\s*\(.*?\)', '', title).strip(); t = re.sub(r'^acting\s+', '', t, flags=re.I); tl = t.lower()
    if org.startswith('MIL-COCOM-') and re.search(r'enlisted', tl): return 'SENIOR-ENLISTED-LEADER'
    if org.startswith('MIL-COCOM-') and re.match(r'^deputy commander', tl): return 'DEPUTY-COMMANDER'
    if org.startswith('MIL-COCOM-') and re.match(r'^commander\b', tl) and 'component' not in tl: return 'COMMANDER'
    if org.startswith('MIL-USSF-') and re.match(r'^commander\b', tl): return 'COMMANDER'
    return slug(t)[:44]
leaders = []; seat_ids = set()
for l in L1:
    t0 = l['title']; ttl, sec = REPL.get(l['id'], (None, ''))
    title_clean = ttl or re.sub(r'\s*\(statutory:.*?\)', '', re.sub(r'^Acting\s+', '', t0)).strip()
    if l['id'] == 'MIL-L-009': title_clean = 'Under Secretary of the Navy'
    sid = f"MIL-S-{l['org_id'][4:]}-{seat_role(title_clean, l['org_id'])}"
    assert sid not in seat_ids, (sid, l['id'], t0); seat_ids.add(sid)
    name = l['name']; named = name and not name.startswith('(')
    row = dict(id=sid, org_id=l['org_id'], title=title_clean, title_secondary=sec, seat_state='filled' if named else ('position-only' if not name else 'people-map'),
               name=name if named else '', name_as_of=TODAY if named else '', rank=l['rank'], acting=l['acting'], performing_for='', person_id='',
               source_url=l['source_url'], source_url_2='', checked_date=l['checked_date'], status=l['status'], verify_method=l['verify_method'],
               parent_check='yes' if l['source_url'] else 'unchecked', people_map_position_id=l['people_map_position_id'], legacy_id=l['id'], notes=l['notes'])
    if l['verify_method'] == 'people-map-link': row['parent_check'] = 'n/a'; row['seat_state'] = 'people-map'
    if l['acting']: row['seat_state'] = 'acting'
    if 'Under Secretary of War' in title_clean or l['verify_method']=='people-map-link': pass
    leaders.append(row)
LB = {r['legacy_id']: r for r in leaders}
# MIL-L-001/002 titles: statutory title, secondary title
LB['MIL-L-001']['notes'] = (LB['MIL-L-001']['notes'] + ' Seat title is the statutory one (10 U.S.C. 113); "Secretary of War" is the secondary title under EO 14347.').strip()
# --- Army
r = LB['MIL-L-003']; r.update(seat_state='acting', notes="Acting Secretary of the Army, designated 2026-09-03 (army.mil bio). Daniel Driscoll stepped down 2026-09-02 (Stars and Stripes 2026-09-04). Telle's Senate-confirmed office is Assistant Secretary of the Army (Civil Works) (PN55-43, 2025-08-02). No SecArmy nominee found (search not exhaustive: UNVERIFIED). Jimmy 2026-12-07: CONFIRMED.")
r = LB['MIL-L-005']; r.update(seat_state='vacant', name='', name_as_of=TODAY, source_url='https://www.army.mil/leaders/csa', status='VERIFIED', parent_check='yes', notes="Seat vacant per army.mil/leaders/csa (Jimmy 2026-12-07: confirmed-vacant). PN1509 (LaNeve to be CSA) received in the Senate 2026-11-16, referred to SASC; no later action shown 2026-12-07. See the performing-the-duties row.")
leaders.append(dict(id='MIL-S-DA-CHIEF-OF-STAFF-OF-THE-ARMY-PTDO', org_id='MIL-DA', title='Chief of Staff of the Army (performing the duties)', title_secondary='', seat_state='ptdo',
    name='Christopher C. LaNeve', name_as_of=TODAY, rank='General', acting='yes', performing_for='MIL-S-DA-CHIEF-OF-STAFF-OF-THE-ARMY', person_id='', source_url='https://www.war.gov/Contact/Mailing-Addresses/',
    source_url_2='https://www.congress.gov/nomination/119th-congress/1509', checked_date=TODAY, status='VERIFIED', verify_method='agent-read', parent_check='yes', people_map_position_id='J-IND-CSA', legacy_id='',
    notes="war.gov Mailing Addresses page lists him as Acting Army Chief of Staff. He is also Vice Chief (MIL-L-006). Nomination PN1509 received 2026-11-16, referred to SASC (congress.gov). Breaking Defense 2026-11-17 reported Lt. Gen. Marcus Evans as the next VCSA nominee (PN not found: UNVERIFIED)."))
# --- Navy
r = LB['MIL-L-008']; r.update(title='Secretary of the Navy', seat_state='acting', name='Hung Cao', name_as_of=TODAY, acting='yes', person_id='MIL-PER-HUNG-CAO', people_map_position_id='P05416',
    source_url='https://www.navy.mil/Leadership/', source_url_2='https://www.congress.gov/nomination/119th-congress/1273/4', status='VERIFIED',
    notes="Acting Secretary of the Navy (assumed duties 2026-04-22 per navy.mil). Acts under 5 U.S.C. 3345(b) as the first assistant (Under Secretary) (Roldemese: OK). Nominated Secretary of the Navy: PN1273-4, received 2026-09-14, Senate Executive Calendar No. 1064 on 2026-12-01 (congress.gov). "
          "10 U.S.C. 8013(a)(2) bars appointing a person within seven years of relief from active duty as a commissioned officer; USNI 2026-12-02 says Cao retired as a captain in October 2021 and needs a waiver from both chambers. Same person, same ID as the Under Secretary seat.")
r = LB['MIL-L-009']; r.update(title='Under Secretary of the Navy', seat_state='incumbent (acting as Secretary)', name='Hung Cao', name_as_of=TODAY, acting='', person_id='MIL-PER-HUNG-CAO', people_map_position_id='P05431',
    source_url='https://www.navy.mil/Leadership/', source_url_2='https://www.congress.gov/nomination/119th-congress/22/1', status='VERIFIED', verify_method='agent-read', parent_check='yes',
    notes="Fixed in round 2 (Jimmy: the seat was not empty). Cao is the Senate-confirmed Under Secretary (PN26-10; sworn in 2025-10-03 per the Jimmy file) and is acting as Secretary of the Navy; he holds both seats. William Toti performs the Under Secretary's duties (see the PTDO row). PN1273-22 nominates Toti to be Under Secretary, vice Cao.")
leaders.append(dict(id='MIL-S-DN-UNDER-SECRETARY-OF-THE-NAVY-PTDO', org_id='MIL-DN', title='Under Secretary of the Navy (performing the duties of)', title_secondary='', seat_state='ptdo',
    name='William Toti', name_as_of=TODAY, rank='', acting='', performing_for='MIL-S-DN-UNDER-SECRETARY-OF-THE-NAVY', person_id='MIL-PER-WILLIAM-TOTI', source_url='https://news.usni.org/2026/12/02/sasc-sends-cao-toti-breckenridge-nominations-to-full-senate',
    source_url_2='https://en.wikipedia.org/wiki/William_Toti', checked_date=TODAY, status='UNVERIFIED', verify_method='agent-read', parent_check='yes', people_map_position_id='P05431', legacy_id='MIL-L-009',
    notes=("PTDO (performing the duties of), not ACTING (Roldemese). Two dated sources kept and they disagree on the end: (1) USNI News 2026-12-02: Toti 'has performed the duties ... since May' (start 2026-05-01 per the navy.mil statement of 2026-05-07 and USNI 2026-05-04); "
           "(2) Wikipedia (not official), read 2026-12-07: PTDO ending 2026-09-15. Nominated Under Secretary 2026-09-14: PN1273-22, Senate Executive Calendar No. 1065 on 2026-12-01 (congress.gov). UNVERIFIED because the current status rests on a news report; the official page does not list him. "
           "Authority for the waiver cited by the Fellowship: 10 U.S.C. 8013(a) (applies to the Secretary seat, i.e. Cao).")))
# --- Space Command SEL
r = LB['MIL-L-082']; r.update(title='Senior Enlisted Leader', name='Jacob C. Simmons', rank='Chief Master Sgt.', source_url='https://www.spacecom.mil/MEDIA/IMAGERY/igphoto/2003276396/', source_url_2='https://www.spacecom.mil/Newsroom/News/Article-Display/Article/4569927/usspacecom-hosts-jsou-enlisted-academy-gateway-course-for-first-time/',
    notes="Fixed in round 2 (Jimmy 2026-12-07: the old row named the wrong person). CMSgt Jacob C. Simmons is the Command Senior Enlisted Leader per spacecom.mil (imagery page caption; spacecom.mil news article of 2026-08-03). Jimmy's bio URL (/Leaders/Bio/Article/1918317/) returns a 404 page when fetched 2026-12-07, so it is not cited, and the /Leaders/ page lists no senior enlisted leader. Chad Stackpole is the HQ Commandant and 'may also represent the CSEL during periods of absence' (spacecom.mil). Name is a dated field; the seat is the office.")
# --- J5
leaders.append(dict(id='MIL-S-JS-J5-DIRECTOR-FOR-STRATEGY-PLANS-AND-POLICY', org_id='MIL-JS-J5', title='Director for Strategy, Plans, and Policy, J5', title_secondary='', seat_state='vacant', name='', name_as_of=TODAY,
    rank='', acting='', performing_for='', person_id='', source_url='https://www.jcs.mil/leadership/biographies/', source_url_2='', checked_date=TODAY, status='UNVERIFIED', verify_method='indexed-copy', parent_check='yes', people_map_position_id='', legacy_id='',
    notes="Vacant: the jcs.mil biographies page (search-indexed copy) lists only a Vice Director for J5. The previous Director was removed about 2026-10-28 (CNN and The Hill, 2026-10-29; news, not official). UNVERIFIED: no official page states the vacancy. No successor named."))
# --- provenance fixes
for k in jimmy_unv:
    r = LB[k]; r['status'] = 'UNVERIFIED'; r['notes'] = (r['notes'] + ' UNVERIFIED (Jimmy 2026-12-07): official page not reached.').strip()
for k in [f"MIL-L-{n:03d}" for n in range(32, 40)]:
    LB[k]['verify_method'] = 'indexed-copy'
for k in ('MIL-L-030', 'MIL-L-031'):
    r = LB[k]; r['verify_method'] = 'direct-read'; r['source_url_2'] = r['source_url']; r['source_url'] = 'https://www.war.gov/Contact/Mailing-Addresses/'
    r['notes'] = (r['notes'] + ' Round 2: read through the war.gov Mailing Addresses page (also the war.gov Chairman and Vice Chairman pages); the jcs.mil biography is the second source (search-indexed copy).').strip()
# person ids for every named holder
for r in leaders:
    if r['name'] and not r['person_id']: r['person_id'] = 'MIL-PER-' + slug(re.sub(r'^(Dr\.|Gen\.|Adm\.)\s*', '', r['name']))
# trust-tier rule
for r in leaders:
    if r['status'] == 'VERIFIED' and (r['parent_check'] not in ('yes', 'n/a') or r['verify_method'] == 'discovery-only'): r['status'] = 'UNVERIFIED'
LEAD_COLS = ['id','org_id','title','title_secondary','seat_state','name','name_as_of','rank','acting','performing_for','person_id','source_url','source_url_2','checked_date','status','verify_method','parent_check','people_map_position_id','legacy_id','notes']
for r in leaders:
    if not r['source_url']:
        r['source_url'] = 'https://www.spaceforce.mil/About-Us/Leadership/'
        r['notes'] = (r['notes'] + ' ' if r['notes'] else '') + 'source_url is the Space Force leadership landing page, not a page read for this record; UNVERIFIED.'
assert all(r['source_url'] for r in leaders)
wr('leaders.csv', LEAD_COLS, leaders)
for r in leaders:
    REG.append(dict(id=r['id'], kind='leader-seat', state='active', replaced_by='', minted='round2', note=''))
    if r['legacy_id'] and not r['id'].endswith('-PTDO'): XW.append(dict(old_id=r['legacy_id'], new_id=r['id'], kind='leader-seat', relation='renamed (seat key = org + title)'))
for l in L1:
    REG.append(dict(id=l['id'], kind='leader-seat', state='retired', replaced_by=LB[l['id']]['id'], minted='round1', note='round-1 sequence id replaced by the seat id'))
XW.append(dict(old_id='MIL-L-009', new_id='MIL-S-DN-UNDER-SECRETARY-OF-THE-NAVY-PTDO', kind='leader-seat', relation='second row split off: Toti performing the duties (the seat itself maps to the first row)'))
# dedupe XW for L-009 ordering is fine

# ===================================================================== INSTALLATIONS
I1 = rd(os.path.join(SNAP, 'installations.csv'))
oid = json.load(open(os.path.join(RAW, 'mirta_oid.json')))['features']
comp = {"usa":"army","usar":"army reserve","armyNationalGuard":"army national guard","usn":"navy","usnr":"navy reserve","usmc":"marine corps","usmcr":"marine corps reserve","usaf":"air force (includes Space Force bases)","afr":"air force reserve","airNationalGuard":"air national guard","whs":"WHS (OSD)","other":"other"}
pool = collections.defaultdict(list)
for f in sorted((x['attributes'] for x in oid), key=lambda a: a['OBJECTID']):
    if f['SITEOPERATIONALSTATUS'].lower() != 'act': continue
    svc = comp.get(f['SITEREPORTINGCOMPONENT'], f['SITEREPORTINGCOMPONENT'])
    if re.search(r'Space Force Base|\bSFB\b|Space Force Station|\bSFS\b', f['SITENAME'].strip()): svc = 'space force (reported under usaf)'
    pool[(f['SITENAME'].strip(), f['FEATURENAME'].strip(), svc, f['STATENAMECODE'].upper())].append(f['OBJECTID'])
inst = []; xw_missing = []
for r in I1:
    k = (r['name'], r['feature_name'], r['reporting_component'], r['state'])
    if not pool.get(k): xw_missing.append(r['id']); continue
    o = pool[k].pop(0); new = f"MIL-I-MIRTA-{o}"
    r2 = dict(r); r2.update(id=new, legacy_id=r['id'], source_feature_id=str(o), site_count='1', member_source_ids='', state_guard_url='', verify_method='direct-read', parent_check='n/a',
              notes="Public MIRTA point (no coordinates kept). ID = OBJECTID of the hosted ArcGIS layer (not guaranteed stable if the layer is republished; the registry would then retire and replace). " + "Dataset vintage about Sept. 2025; names may lag 2025-26 renamings.")
    inst.append(r2); XW.append(dict(old_id=r['id'], new_id=new, kind='installation', relation='re-keyed to source feature OBJECTID'))
    REG.append(dict(id=r['id'], kind='installation', state='retired', replaced_by=new, minted='round1', note=''))
assert not xw_missing, xw_missing[:5]
# --- roll up the 172 Army National Guard-reported sites into per-state counts
JF = {}
for r in O:
    m = re.match(r'Joint Force Headquarters - (.*?)( National Guard)?$', r['name'])
    if m:
        u = re.search(r'https?://\S+', r['notes']); JF[STNAME.get(m.group(1).strip(), m.group(1).strip())] = (m.group(1).strip(), r['id'], u.group(0).rstrip('.;') if u else '')
ng = [r for r in inst if r['reporting_component'] == 'army national guard']
keep = [r for r in inst if r['reporting_component'] != 'army national guard']
roll = collections.defaultdict(list)
for r in ng: roll[r['state']].append(r)
for st, rows in sorted(roll.items()):
    nm, jid, url = JF.get(st, (st, '', ''))
    new = f"MIL-I-NGARMORY-{st}"
    keep.append(dict(id=new, name=f"Army National Guard-reported MIRTA sites, {nm} (count)", feature_name='', reporting_component='army national guard', state=st, country='USA', joint_base='',
        source_url=rows[0]['source_url'], dataset_url=rows[0]['dataset_url'], checked_date=TODAY, status='VERIFIED', verify_method='direct-read', parent_check='yes' if jid else 'unchecked',
        legacy_id='; '.join(x['legacy_id'] for x in rows), source_feature_id='', site_count=str(len(rows)), member_source_ids='; '.join(x['source_feature_id'] for x in rows), state_guard_url=url,
        notes=f"Rolled up (Martin, Fellowship): {len(rows)} Army National Guard-reported MIRTA sites in {nm}, by count only; the individual names and ids are retired. Linked to {jid or 'no JFHQ row found'}; state Guard site as listed by the National Guard Bureau."))
    for x in rows:
        XW.append(dict(old_id=x['legacy_id'], new_id=new, kind='installation', relation='rolled up (many-to-one); the MIRTA OBJECTID is kept in member_source_ids'))
        XW[:] = [y for y in XW if not (y['old_id'] == x['legacy_id'] and y['new_id'] == x['id'])]
        for rg in REG:
            if rg['id'] == x['legacy_id']: rg['replaced_by'] = new; rg['note'] = 'rolled up into a state count row'
    REG.append(dict(id=new, kind='installation-rollup', state='active', replaced_by='', minted='round2', note=''))
for r in inst:
    if r['reporting_component'] != 'army national guard': REG.append(dict(id=r['id'], kind='installation', state='active', replaced_by='', minted='round2', note=''))
assert len(ng) == 172 and len(keep) - len(roll) == 532, (len(ng), len(keep), len(roll))
keep.sort(key=lambda r: (r['state'], r['id']))
ICOLS = ['id','name','feature_name','reporting_component','state','country','joint_base','site_count','source_feature_id','member_source_ids','state_guard_url','source_url','dataset_url','checked_date','status','verify_method','parent_check','legacy_id','notes']
wr('installations.csv', ICOLS, keep)

# ===================================================================== HEADCOUNTS
H = rd(os.path.join(SNAP, 'headcounts.csv'))
for r in H:
    r['verify_method'] = 'direct-read'; r['parent_check'] = 'yes' if r['org_id'] else 'n/a'
    if 'nearest node' in r['notes']: r['parent_check'] = 'implied'
    if 'Carried from us_people_map' in r['notes']: r['verify_method'] = 'people-map-link'; r['parent_check'] = 'yes'
    if r['status'] == 'VERIFIED' and r['parent_check'] not in ('yes', 'n/a'): r['status'] = 'UNVERIFIED'; r['notes'] += ' UNVERIFIED: attached to the nearest org node only.'
    REG.append(dict(id=r['id'], kind='headcount', state='active', replaced_by='', minted='round1', note=''))
wr('headcounts.csv', ['id','org_id','measure','value','as_of','source_url','file_url','checked_date','status','verify_method','parent_check','notes'], H)

# ===================================================================== LEGAL BACKBONE (the fifth file)
LB_ROWS = []
for line in open(os.path.join(SNAP, 'legal_backbone.md'), encoding='utf8'):
    m = re.match(r'\| (\d+) U\.S\.C\. (\S+) \| (.*?) \| `(.*?)` \| (https\S+) \|', line)
    if m:
        t, s, h, path, url = m.groups()
        LB_ROWS.append(dict(id=f"MIL-LB-{t}-{s.upper()}", title=t, section=s, citation=f"{t} U.S.C. {s}", heading=h, local_path=path, source_url=url, checked_date=TODAY,
            status='UNVERIFIED' if 'not found' in h else 'VERIFIED', verify_method='statute', parent_check='n/a', notes=''))
have = {(r['title'], r['section']) for r in LB_ROWS}
def heading(t, s):
    x = usc_section(t, s); return re.sub(r'^§\s*\S+\.\s*', '', x.split('(a)')[0].split(' (a) ')[0])[:140].strip() if x else None
EXTRA = [('10','251'),('10','252'),('10','253'),('10','254'),('10','255'),('10','12406'),('10','12301'),('10','10501'),('10','10502'),('10','10506'),('10','8015'),('10','10105'),('18','1385'),('32','325'),('32','502'),('5','3345'),('3','19')]
for t, s in EXTRA:
    if (t, s) in have: continue
    h = heading(t, s)
    LB_ROWS.append(dict(id=f"MIL-LB-{t}-{s.upper()}", title=t, section=s, citation=f"{t} U.S.C. {s}", heading=h or '[not found in local copy; UNVERIFIED]', local_path=f"../us_code/xml/usc{int(t):02d}.xml#/us/usc/t{t}/s{s}",
        source_url=USC(t, s), checked_date=TODAY, status='VERIFIED' if h else 'UNVERIFIED', verify_method='statute', parent_check='n/a', notes='Added in round 2 for the crisis page or the leaders rows.'))
    have.add((t, s))
wr('legal_backbone.csv', ['id','citation','heading','local_path','source_url','checked_date','status','verify_method','parent_check','notes'], LB_ROWS)
for r in LB_ROWS: REG.append(dict(id=r['id'], kind='legal-section', state='active', replaced_by='', minted='round1' if (r['title'], r['section']) not in set(EXTRA) else 'round2', note=''))

# ===================================================================== registry, crosswalk, stats, log
wr('id_registry.csv', ['id','kind','state','replaced_by','minted','note'], REG)
XW = [x for x in XW if x['old_id'] != x['new_id']]
wr('id_crosswalk.csv', ['old_id','new_id','kind','relation'], XW)
st = dict(orgs=len(O), leaders=len(leaders), installations=len(keep), headcounts=len(H), legal_backbone=len(LB_ROWS),
          orgs_unverified=sum(r['status'] != 'VERIFIED' for r in O), leaders_unverified=sum(r['status'] != 'VERIFIED' for r in leaders), installations_unverified=sum(r['status'] != 'VERIFIED' for r in keep),
          headcounts_unverified=sum(r['status'] != 'VERIFIED' for r in H), legal_unverified=sum(r['status'] != 'VERIFIED' for r in LB_ROWS),
          orgs_parent_check=dict(collections.Counter(r['parent_check'] for r in O)), orgs_by_method=dict(collections.Counter(r['verify_method'] for r in O)),
          leaders_named=sum(bool(r['name']) for r in leaders), crosswalk_rows=len(XW), registry_active=sum(r['state'] == 'active' for r in REG), registry_retired=sum(r['state'] == 'retired' for r in REG),
          ng_armory_rollup_rows=len(roll), guard_sites_rolled=len(ng), wings_added=n_wing, army_units_added=n_army, parent_checks_failed=failed, wings_skipped=WING_SKIPPED)
json.dump(st, open(os.path.join(ROOT, 'build_stats.json'), 'w'), indent=1)
open(os.path.join(ROOT, 'change_log.md'), 'w').write("# Round 2 change log (2026-12-07 PT)\n\nGenerated by tools/round2.py.\n\n" + "\n".join(LOG) + "\n")
print(json.dumps({k: v for k, v in st.items() if k not in ('wings_skipped',)}, indent=1))
print('wings skipped:', WING_SKIPPED[:12])
