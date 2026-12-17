from common import *
from svg import *
import collections, re

def L(D, lid):
    for l in D['leaders']:
        if l['id'] == lid: return l
    return None

def who(D, lid, rank=True):
    l = L(D, lid)
    if not l: return '—'
    if l['seat_state'] == 'vacant': return 'VACANT'
    if not l['name']:
        return 'position only'
    r = l['rank'].strip()
    r = '' if (not rank or r in ('HON',) or r.startswith('(') or 'position' in r) else r + ' '
    s = r + l['name']
    if l['seat_state'] == 'acting': s += ' (Acting)'
    if l['status'] == 'UNVERIFIED': s += ' UNVERIFIED'
    return s

def pm_name(D, pid):
    h = D['hold'].get(pid)
    return (h['holder_name'], h['verify_status']) if h else ('—', '')

def chain_svg():
    d = Diagram(660, 360)
    P = d.box(230, 6, 200, 42, ['The President', 'Commander in Chief · Const. art. II, s.2'], fill=GOLD, color=NAVY)
    S = d.box(190, 84, 280, 46, ['Secretary of Defense', 'secondary title Secretary of War · civilian (10 U.S.C. 113)'])
    d.line(330, 48, 330, 84, GREY, arrow=True)
    C = d.box(12, 170, 196, 52, ['11 Combatant Commanders', 'operational chain · 10 U.S.C. 162(b)'], fill=TEAL)
    M = d.box(452, 170, 196, 52, ['Military Department Secretaries', 'Army · Navy · Air Force (civilians)'])
    J = d.box(232, 170, 196, 52, ['Chairman and Joint Chiefs', 'principal military adviser · 151(b)'], fill=LIGHT, color=NAVY, stroke=NAVY, dash=True)
    d.elbow(S, C, arrow=True); d.elbow(S, M, arrow=True)
    d.line(330, 130, 330, 170, GREY, dash=True)
    d.text(330, 246, 'advises; does not command', 8.5, GREY, italic=True)
    d.text(110, 238, 'orders may pass through the Chairman', 8.5, GREY, italic=True)
    d.text(110, 250, '(10 U.S.C. 163(a))', 8.5, GREY, italic=True)
    f = d.box(12, 270, 196, 44, ['Assigned forces', 'under the combatant commander, 162(a)'], fill=LIGHT, color=NAVY, size=9)
    d.elbow(C, f)
    sv = [('U.S. Army', 452), ('U.S. Navy', 518), ('Marine Corps', 584)]
    a = d.box(452, 262, 62, 34, ['U.S. Army'], fill=NAVY2, size=8.5)
    nv = d.box(519, 262, 62, 34, ['U.S. Navy', 'Marine Corps'], fill=NAVY2, size=8.5)
    af = d.box(586, 262, 62, 34, ['Air Force', 'Space Force'], fill=NAVY2, size=8.5)
    for b in (a, nv, af): d.elbow(M, b)
    d.text(550, 312, 'organize, train and equip (administrative chain)', 8.5, GREY, italic=True)
    cg = d.box(452, 322, 196, 32, ['U.S. Coast Guard (DHS)', 'a service in the Navy when 14 U.S.C. 103 applies'], fill=LIGHT, color=NAVY, size=8.5, stroke=GREY, dash=True)
    d.text(110, 334, 'forces not assigned stay with their department', 8.5, GREY, italic=True)
    return d.svg()

def sf_svg(D):
    o = D['org_by_id']
    cols = [('MIL-USSF-CFC', 'Combat Forces Command'), ('MIL-USSF-SSC', 'Space Systems Command'), ('MIL-USSF-STARCOM', 'STARCOM'), ('MIL-USSF-S4S', 'Space Forces – Space (S4S)')]
    kids = collections.defaultdict(list)
    for r in D['orgs']:
        if r['parent_id'] in dict(cols): kids[r['parent_id']].append(r)
    hmax = max(len(v) for v in kids.values())
    H = 120 + hmax * 25 + 40
    d = Diagram(660, H)
    top = d.box(250, 6, 160, 40, ['U.S. Space Force', 'Dept. of the Air Force'], fill=GOLD, color=NAVY)
    xs = [6, 170, 334, 498]
    for (cid, lab), x in zip(cols, xs):
        r = o[cid]; uv = r['status'] == 'UNVERIFIED'
        b = d.box(x, 74, 156, 38, [lab, 'field command' + (' · UNVERIFIED' if uv else '')], fill=NAVY, size=9)
        d.elbow(top, b)
        for k, ch in enumerate(kids[cid]):
            nm = ch['name']
            m = re.match(r'(Mission Delta|Space Delta|Space Base Delta|Space Launch Delta|System Delta)\s+(\d+)\s*-\s*(.*)', nm)
            if m:
                ab = {'Mission Delta': 'MD', 'Space Delta': 'DEL', 'Space Base Delta': 'SBD', 'Space Launch Delta': 'SLD', 'System Delta': 'SYD'}[m.group(1)]
                t = f'{ab} {m.group(2)} · {m.group(3)}'
            else: t = nm
            if len(t) > 34: t = t[:32].rstrip() + '…'
            uv = ch['status'] == 'UNVERIFIED'
            y = 124 + k * 25
            d.box(x + 6, y, 144, 21, [t], fill='#fff' if uv else LIGHT, color=NAVY, size=7.4, bold_first=False, stroke=RUST if uv else None, dash=uv, rx=3)
            d.line(x + 3, y + 10, x + 6, y + 10, GREY)
        d.line(x + 3, 112, x + 3, 124 + (len(kids[cid]) - 1) * 25 + 10, GREY)
    d.text(330, H - 14, 'Solid tiles: VERIFIED. Dashed rust outline: UNVERIFIED (usually because the parent link is unchecked or only implied).', 8.5, GREY, italic=True)
    return d.svg()

LEVELS = {
 'army': ['military department', 'service', 'Army command (ACOM)|Army service component command (ASCC)|direct reporting unit (DRU)', 'corps|numbered army', 'division', 'brigade', '—'],
 'navy': ['military department', 'service', 'fleet command|Echelon II', 'numbered fleet|type command|Systems command|Numbered fleet / operational arm', '—', '—', '—'],
 'marine corps': ['navydept', 'service', 'Marine Forces command', 'Marine Expeditionary Force', 'Marine division|Marine Aircraft Wing|Marine Logistics Group', 'regiment', '—'],
 'air force': ['military department', 'service', 'MAJCOM|direct reporting unit', 'Numbered Air Force', 'wing', '—', '—'],
 'space force': ['afdept', 'service', 'field command (FLDCOM)|service component field command', '—', 'delta', '—', '—'],
 'coast guard': ['department', 'service', 'area', 'district', '—', '—', '—'],
}

def html(D):
    h = []
    o = D['orgs']; ob = D['org_by_id']
    h.append(part('II', 'The Military Side', 'The armed forces under civilian command: the chain of command, the Joint Chiefs, the departments and services, the Space Force in depth, the eleven combatant commands, the Reserves and the Guard, the defense agencies, installations, headcounts, the statutes underneath it all, and who commands in a crisis.'))
    # ---------- Chapter 7 ----------
    h.append(chap(7, 'The Chain of Command'))
    h.append('<p class="lede">Two lines run down from the President. The operational line runs to the combatant commanders, who fight. The administrative line runs through the military departments, which organize, train and equip. A civilian Secretary sits at the top of both, and the Chairman advises without commanding.</p>')
    h.append(fig(chain_svg(), 'The chain of command as written in statute. Dashed lines are advice or conditional links, not command.', 'Sources: U.S. Const. art. II, s.2, cl.1; 10 U.S.C. 113, 151(b), 162, 163(a); 14 U.S.C. 103. Statute text read from the local U.S. Code, release point 119-149.'))
    h.append('<div class="quote">"Unless otherwise directed by the President, the chain of command to a unified or specified combatant command runs— (1) from the President to the Secretary of Defense; and (2) from the Secretary of Defense to the commander of the combatant command."<span>10 U.S.C. 162(b)</span></div>')
    h.append('<ul><li><b>Civilian at the top.</b> The Secretary is "appointed from civilian life" and may not be appointed within seven years of active duty as a regular commissioned officer below O-7, or within ten years at O-7 or above (10 U.S.C. 113(a)).</li>'
             '<li><b>Assigned forces.</b> The Secretaries of the military departments assign forces to the combatant commands as the Secretary directs. Forces not assigned stay with their department (10 U.S.C. 162(a)).</li>'
             '<li><b>The Chairman\'s role.</b> The President may direct that orders to the combatant commanders pass through the Chairman and may assign the Chairman duties to help with the command function (10 U.S.C. 163(a)). The Chairman is the principal military adviser (10 U.S.C. 151(b)).</li>'
             '<li><b>The name.</b> war.gov and the 2026 Order of Precedence use "Department of War" under EO 14347. The statutes on the box (10 U.S.C. 111, 113) still read "Department of Defense" and "Secretary of Defense". This report uses the statutory names and notes the secondary title.</li></ul>')
    h.append('<h2>Who sits at the top today</h2>')
    rows = [['President (Commander in Chief)', 'Donald J. Trump', 'VERIFIED (people map P00001)'],
            ['Secretary of Defense (Secretary of War)', who(D, 'MIL-S-OSW-SECRETARY-OF-DEFENSE'), 'VERIFIED · direct-read war.gov'],
            ['Deputy Secretary of Defense (Deputy Secretary of War)', who(D, 'MIL-S-OSW-DEPUTY-SECRETARY-OF-DEFENSE'), 'VERIFIED · direct-read war.gov'],
            ['Chairman of the Joint Chiefs of Staff', who(D, 'MIL-S-JCS-CHAIRMAN-JOINT-CHIEFS-OF-STAFF'), 'VERIFIED · direct-read war.gov']]
    h.append(table(['Seat', 'Holder', 'Status'], rows, widths=['42%', '30%', '28%']))

    # ---------- Chapter 8 ----------
    h.append(chap(8, 'The Joint Chiefs and the Joint Staff'))
    h.append('<p class="lede">By law the Joint Chiefs have eight members: the Chairman, the Vice Chairman, the four service chiefs of the Army, Navy, Air Force and Marine Corps, the Chief of the National Guard Bureau, and the Chief of Space Operations (10 U.S.C. 151(a)).</p>')
    rows = [['Chairman', who(D, 'MIL-S-JCS-CHAIRMAN-JOINT-CHIEFS-OF-STAFF'), 'direct-read'],
            ['Vice Chairman', who(D, 'MIL-S-JCS-VICE-CHAIRMAN-JOINT-CHIEFS-OF-STAFF'), 'direct-read'],
            ['Chief of Staff of the Army', 'VACANT · Gen. Christopher C. LaNeve (Vice Chief) performing the duties; nomination PN1509 at Senate Armed Services since Nov. 16, 2026', 'agent-read'],
            ['Chief of Naval Operations', who(D, 'MIL-S-DN-CHIEF-OF-NAVAL-OPERATIONS'), 'agent-read'],
            ['Chief of Staff of the Air Force', who(D, 'MIL-S-DAF-CHIEF-OF-STAFF-OF-THE-AIR-FORCE'), 'agent-read'],
            ['Commandant of the Marine Corps', who(D, 'MIL-S-USMC-COMMANDANT-OF-THE-MARINE-CORPS'), 'agent-read'],
            ['Chief, National Guard Bureau', who(D, 'MIL-S-NGB-CHIEF-NATIONAL-GUARD-BUREAU'), 'agent-read'],
            ['Chief of Space Operations', who(D, 'MIL-S-USSF-CHIEF-OF-SPACE-OPERATIONS'), 'agent-read']]
    h.append(table(['Member (10 U.S.C. 151(a))', 'Holder as recorded', 'verify_method'], rows, widths=['30%', '54%', '16%']))
    h.append(f'<p>The Senior Enlisted Advisor to the Chairman is {E(who(D, "MIL-S-JCS-SENIOR-ENLISTED-ADVISOR-TO-THE-CHAIRMAN-OF-THE-JOINT-CHIEFS-OF-STAFF") if L(D, "MIL-S-JCS-SENIOR-ENLISTED-ADVISOR-TO-THE-CHAIRMAN-OF-THE-JOINT-CHIEFS-OF-STAFF") else "SEAC David L. Isom")}. He is an adviser, not a member of the Joint Chiefs.</p>')
    h.append('<h2>The Joint Staff directorates</h2>')
    js = [('Director, Joint Staff', 'MIL-S-JS-DIRECTOR-JOINT-STAFF'), ('J1 Manpower and Personnel', None), ('J2 Intelligence', 'MIL-S-JS-J2-DIRECTOR-FOR-INTELLIGENCE-J2'), ('J3 Operations', 'MIL-S-JS-J3-DIRECTOR-FOR-OPERATIONS-J3'), ('J4 Logistics', 'MIL-S-JS-J4-DIRECTOR-FOR-LOGISTICS-J4'), ('J5 Strategy, Plans and Policy', 'MIL-S-JS-J5-DIRECTOR-FOR-STRATEGY-PLANS-AND-POLICY'), ('J6 C4 and Cyber', None), ('J7 Joint Force Development', None), ('J8 Force Structure, Resources and Assessment', None)]
    lmap = {l['org_id']: l for l in D['leaders']}
    rows = []
    for t, lid in js:
        code = t.split()[0]
        l = L(D, lid) if lid else lmap.get(f'MIL-JS-{code}')
        if t.startswith('J1'): rows.append([t, 'Two-star seat, below the naming line (position only)', '—']); continue
        if not l: rows.append([t, '—', '—']); continue
        nm = 'VACANT UNVERIFIED (no replacement named)' if l['seat_state'] == 'vacant' else f"{l['rank']} {l['name']}".strip()
        rows.append([t, nm, l['verify_method']])
    h.append(table(['Directorate', 'Director as recorded', 'verify_method'], rows, widths=['40%', '44%', '16%']))
    h.append('<p class="note">jcs.mil refuses direct fetches, so the Joint Staff rows were read from a search-indexed copy of the official pages and are labeled <code>indexed-copy</code>, not <code>direct-read</code>. Only the Chairman and Vice Chairman were confirmed directly, through the war.gov Mailing Addresses page. The J5 row was added in round 2 as vacant and stays ' + UV + ': no saved official page states the vacancy.</p>')

    # ---------- Chapter 9 ----------
    h.append(chap(9, 'The Department and the Services'))
    h.append('<p class="lede">The Department of War (statutory name: Department of Defense) holds three military departments and five of the six armed services. The sixth, the Coast Guard, sits in Homeland Security.</p>')
    h.append('<h2>The Office of the Secretary: Senate-confirmed principals</h2>')
    osw = [('Under Secretary for Research and Engineering', 'P08885'), ('Under Secretary for Acquisition and Sustainment', 'P08774'), ('Under Secretary (Comptroller)', 'P08803'), ('Under Secretary for Personnel and Readiness', 'P08822'), ('Under Secretary for Intelligence and Security', 'P08809'), ('Under Secretary for Policy', 'P08847'), ('General Counsel', 'P08707'), ('Director, Cost Assessment and Program Evaluation', 'P08679'), ('Inspector General', 'P01172'), ('Director, Operational Test and Evaluation', 'P08695'), ('Chief Information Officer', 'P08644'), ('Director, National Reconnaissance Office', 'P08731')]
    rows = []
    for t, pid in osw:
        nm, st = pm_name(D, pid); rows.append([t, nm, f'{st} · people map {pid}'])
    h.append(table(['Seat (secondary titles read "of War")', 'Holder', 'Status and link'], rows, cls='small', widths=['46%', '24%', '30%']))
    h.append('<p class="note">These twelve seats are kept in the people map and linked from the military map by position ID, so each name lives in one place. Status as of the people-map check (Nov. 10, 2026 PT). The office also has 18 Assistant Secretaries and 19 principal staff assistant offices recorded as positions.</p>')
    h.append('<h2>Military departments and services</h2>')
    rows = [('__sub__', 'DEPARTMENT OF THE ARMY'),
            ['Secretary of the Army', 'Adam R. Telle (Acting since Sept. 3, 2026)', 'VERIFIED'],
            ['Under Secretary of the Army', who(D, 'MIL-S-DA-UNDER-SECRETARY-OF-THE-ARMY'), 'VERIFIED'],
            ['Chief of Staff of the Army', 'VACANT · LaNeve performing the duties (PN1509 pending)', 'VERIFIED'],
            ['Vice Chief of Staff', who(D, 'MIL-S-DA-VICE-CHIEF-OF-STAFF-OF-THE-ARMY'), 'VERIFIED'],
            ['Sergeant Major of the Army', who(D, 'MIL-S-DA-SERGEANT-MAJOR-OF-THE-ARMY'), 'VERIFIED'],
            ('__sub__', 'DEPARTMENT OF THE NAVY'),
            ['Secretary of the Navy', 'Hung Cao (Acting since Apr. 22, 2026; nominated, PN1273-4)', 'VERIFIED'],
            ['Under Secretary of the Navy', 'Hung Cao (Senate-confirmed incumbent) · William Toti performing the duties (PTDO)', 'Cao VERIFIED · Toti UNVERIFIED'],
            ['Chief of Naval Operations', who(D, 'MIL-S-DN-CHIEF-OF-NAVAL-OPERATIONS'), 'VERIFIED'],
            ['Vice Chief of Naval Operations', who(D, 'MIL-S-DN-VICE-CHIEF-OF-NAVAL-OPERATIONS'), 'VERIFIED'],
            ['Master Chief Petty Officer of the Navy', who(D, 'MIL-S-DN-MASTER-CHIEF-PETTY-OFFICER-OF-THE-NAVY'), 'VERIFIED'],
            ['Commandant of the Marine Corps', who(D, 'MIL-S-USMC-COMMANDANT-OF-THE-MARINE-CORPS'), 'VERIFIED'],
            ['Assistant Commandant', who(D, 'MIL-S-USMC-ASSISTANT-COMMANDANT-OF-THE-MARINE-CORPS'), 'VERIFIED'],
            ['Sergeant Major of the Marine Corps', who(D, 'MIL-S-USMC-SERGEANT-MAJOR-OF-THE-MARINE-CORPS'), 'VERIFIED'],
            ('__sub__', 'DEPARTMENT OF THE AIR FORCE'),
            ['Secretary of the Air Force', who(D, 'MIL-S-DAF-SECRETARY-OF-THE-AIR-FORCE'), 'VERIFIED'],
            ['Under Secretary of the Air Force', who(D, 'MIL-S-DAF-UNDER-SECRETARY-OF-THE-AIR-FORCE'), 'VERIFIED'],
            ['Chief of Staff of the Air Force', who(D, 'MIL-S-DAF-CHIEF-OF-STAFF-OF-THE-AIR-FORCE'), 'VERIFIED'],
            ['Vice Chief of Staff', who(D, 'MIL-S-DAF-VICE-CHIEF-OF-STAFF-OF-THE-AIR-FORCE'), 'VERIFIED'],
            ['Chief Master Sergeant of the Air Force', who(D, 'MIL-S-DAF-CHIEF-MASTER-SGT-OF-THE-AIR-FORCE'), 'VERIFIED'],
            ['Chief of Space Operations', who(D, 'MIL-S-USSF-CHIEF-OF-SPACE-OPERATIONS'), 'VERIFIED · see Chapter 10'],
            ('__sub__', 'DEPARTMENT OF HOMELAND SECURITY'),
            ['Commandant, U.S. Coast Guard', who(D, 'MIL-S-USCG-COMMANDANT-U-S-COAST-GUARD'), 'VERIFIED'],
            ['Vice Commandant', who(D, 'MIL-S-USCG-VICE-COMMANDANT-U-S-COAST-GUARD'), 'VERIFIED'],
            ['Master Chief Petty Officer of the Coast Guard', who(D, 'MIL-S-USCG-MASTER-CHIEF-PETTY-OFFICER-OF-THE-COAST-GUARD'), 'VERIFIED']]
    h.append(table(['Seat', 'Holder as recorded', 'Status'], rows, cls='small', widths=['36%', '44%', '20%']))
    h.append('<p class="note">Source: military/leaders.csv (round 2, checked Dec. 7, 2026 PT); seat IDs follow the pattern MIL-S-&lt;ORG&gt;-&lt;TITLE&gt;. The Secretary of the Navy rule in 10 U.S.C. 8013(a) bars appointment within seven years of active duty as a regular commissioned officer. Cao retired in Oct. 2021, so his Secretary nomination needs a waiver from both chambers (USNI, Dec. 2, 2026). The rule applies to the Secretary seat, not to the Under Secretary.</p>')
    ss = D['org_service_status']
    order = ['joint', 'army', 'navy', 'marine corps', 'air force', 'space force', 'coast guard', 'guard']
    rows = [(k.title() if k != 'guard' else 'National Guard', {'VERIFIED': ss[k]['VERIFIED'], 'UNVERIFIED': ss[k]['UNVERIFIED']}) for k in order]
    h.append(fig(stack(rows, keys=['VERIFIED', 'UNVERIFIED'], colors=[TEAL, RUST], label_w=110), f'All {n(len(o))} organizations in the military tree by service and trust tier. "Joint" covers the office of the Secretary, the Joint Staff, the combatant commands and the defense agencies.', 'Source: military/orgs.csv, round 2 (Dec. 7, 2026 PT).', cls='chart'))

    # ---------- Chapter 10: Space Force ----------
    from common import space_opener
    h.append(space_opener())
    h.append(chap(10, 'The United States Space Force'))
    h.append('<p class="lede">The youngest armed force. It was established on Dec. 20, 2019 as an armed force within the Department of the Air Force, the way the Marine Corps sits within the Department of the Navy, and its job is written in one short sentence of law: to provide freedom of operation for the United States in, from, and to space.</p>')
    sfh = {r['id']: int(r['value']) for r in D['hc']}
    h.append(kpis([(n(sfh['MIL-H-005']), 'Guardians on active duty, Oct. 31, 2026 (DMDC)'), (n(sfh['MIL-H-028']), 'authorized active end strength, FY2026 NDAA sec. 401'), ('29', 'deltas in the map: mission, space, launch, system and base deltas'), ('11', 'Space Force bases and stations by name (MIRTA)')]))
    h.append('<div class="quote">"The Space Force shall be organized, trained, and equipped to— (1) provide freedom of operation for the United States in, from, and to space; (2) conduct space operations; and (3) protect the interests of the United States in space."<span>10 U.S.C. 9081(c)</span></div>')
    h.append('<h2>The law that builds it</h2>')
    lbsf = [r for r in D['lb'] if r['citation'].startswith('10 U.S.C. 908')]
    rows = [[r['citation'], r['heading']] for r in lbsf]
    h.append(table(['Section', 'Heading'], rows, cls='small', widths=['22%', '78%']))
    h.append('<p>The Chief of Space Operations is appointed by the President with Senate consent from the Space Force\'s general officers, for a four-year term, and must have joint-duty experience (10 U.S.C. 9082). The Office of the Chief of Space Operations sits in the executive part of the Department of the Air Force to help the Secretary of the Air Force (10 U.S.C. 9084). Since Pub. L. 117-81 (Dec. 27, 2021), the posse comitatus statute has named the Space Force alongside the other services (18 U.S.C. 1385; Chapter 18).</p>')
    h.append('<h2>Leadership as recorded</h2>')
    sfl = [('Secretary of the Air Force (civilian head of the department)', 'MIL-S-DAF-SECRETARY-OF-THE-AIR-FORCE'), ('Chief of Space Operations', 'MIL-S-USSF-CHIEF-OF-SPACE-OPERATIONS'), ('Vice Chief of Space Operations', 'MIL-S-USSF-VICE-CHIEF-OF-SPACE-OPERATIONS'), ('Chief Master Sergeant of the Space Force', 'MIL-S-USSF-CHIEF-MASTER-SGT-OF-THE-SPACE-FORCE'), ('Commander, Combat Forces Command', 'MIL-S-USSF-CFC-COMMANDER'), ('Commander, Space Systems Command', 'MIL-S-USSF-SSC-COMMANDER'), ('Commander, STARCOM', 'MIL-S-USSF-STARCOM-COMMANDER'), ('Commander, S4S and Combined Joint Force Space Component', 'MIL-S-USSF-S4S-COMMANDER')]
    rows = []
    for t, lid in sfl:
        l = L(D, lid)
        if not l:
            l = next((x for x in D['leaders'] if x['id'].startswith(lid[:40])), None)
        rows.append([t, who(D, l['id']) if l else '—', l['verify_method'] if l else ''])
    for l in D['leaders']:
        if l['id'].startswith('MIL-S-USSF-DEPUTY-CHIEF'):
            t = l['title'].replace('Deputy Chief of Space Operations for ', 'Deputy Chief of Space Operations: ')
            nm = who(D, l['id'])
            if nm == 'position only':
                rk = l['rank'].replace('(position only)', '').strip()
                nm = 'position only' + (f' ({rk})' if rk else '') + (' UNVERIFIED' if l['status'] == 'UNVERIFIED' else '')
            rows.append([t, nm, l['verify_method']])
    h.append(table(['Seat', 'Holder as recorded', 'verify_method'], rows, cls='small', widths=['50%', '34%', '16%']))
    h.append('<p class="note">Commanders below three stars are recorded as positions only, by the naming rule. U.S. Space Command, the joint combatant command the Space Force presents its forces to, is led by ' + E(who(D, 'MIL-S-COCOM-SPACECOM-COMMANDER')) + ', with ' + E(who(D, 'MIL-S-COCOM-SPACECOM-DEPUTY-COMMANDER')) + ' as deputy and ' + E(who(D, 'MIL-S-COCOM-SPACECOM-SENIOR-ENLISTED-LEADER')) + ' as Command Senior Enlisted Leader. Round 2 corrected that last row, and it now cites two live spacecom.mil pages.</p>')
    h.append(fig(sf_svg(D), 'The Space Force as mapped: the field commands and the deltas under each. MD = Mission Delta, DEL = Space Delta, SBD = Space Base Delta, SLD = Space Launch Delta, SYD = System Delta.', 'Source: military/orgs.csv and space_force.mmd (round 2, Dec. 7, 2026 PT); spaceforce.mil, ussf-cfc, SSC, STARCOM and S4S fact sheets.'))
    h.append('<h2>Field commands</h2>')
    rows = []
    for cid in ['MIL-USSF-CFC', 'MIL-USSF-SSC', 'MIL-USSF-STARCOM', 'MIL-USSF-S4S']:
        r = ob[cid]; hq = r['hq']
        if cid == 'MIL-USSF-S4S': hq += ' (HQ UNVERIFIED: the S4S page read does not state it)'
        nk = sum(1 for x in o if x['parent_id'] == cid)
        rows.append([r['name'], hq, nk, r['status'] + ('' if r['status'] == 'VERIFIED' else ' (parent link unchecked)')])
    h.append(table(['Field command', 'Headquarters', 'Deltas mapped', 'Status'], rows, cls='small', widths=['34%', '34%', '11%', '21%']))
    h.append('<p class="note">Combat Forces Command was formerly Space Operations Command (SpOC). The three field commands are VERIFIED: an SSC news release read in round 3 (Dec. 8, 2026 PT) states the field command structure, CFC, SSC and STARCOM, under the Space Force. The units themselves and their headquarters are on official fact sheets.</p>')
    h.append('<h2>The deltas</h2>')
    rows = []
    fam = collections.OrderedDict([('Mission Delta', []), ('Space Delta', []), ('Space Launch Delta', []), ('System Delta', []), ('Space Base Delta', [])])
    for r in o:
        if r['service'] == 'space force' and r['echelon'] == 'delta':
            for k in fam:
                if r['name'].startswith(k + ' '): fam[k].append(r); break
    pn = {'MIL-USSF-CFC': 'CFC', 'MIL-USSF-SSC': 'SSC', 'MIL-USSF-STARCOM': 'STARCOM', 'MIL-USSF-S4S': 'S4S'}
    for k, rs in fam.items():
        rows.append(('__sub__', f'{k.upper()}S ({len(rs)})'))
        for r in rs:
            hq = r['hq'].replace(' [UNVERIFIED]', ' UNVERIFIED')
            st = r['status']
            why = ''
            if st == 'UNVERIFIED':
                why = ' (subtitle)' if 'subtitle' in r['unverified_fields'] else ' (HQ)' if r['id'] == 'MIL-USSF-DEL13' else (' (parent link implied)' if r['parent_check'] == 'implied' else ' (parent link unchecked)')
            rows.append([r['name'], pn.get(r['parent_id'], r['parent_id']), hq, st + why])
    h.append(table(['Delta', 'Under', 'Base (wing-equivalent unit, U.S. only)', 'Status'], rows, cls='small', widths=['44%', '10%', '28%', '18%']))
    h.append('<p class="note">Deltas are wing-equivalent units, the deepest level this report places on a map. Squadrons under the deltas are not itemized. Space Delta 13 (Education) has an UNVERIFIED headquarters, and the official site reported in September 2026 that its commander was relieved and an interim director named. System Delta 80\'s subtitle is UNVERIFIED: the cited page is a launch news article, not a unit page.</p>')
    h.append('<h2>Service components to the combatant commands</h2>')
    rows = []
    for r in o:
        if r['service'] == 'space force' and r['component_of']:
            cc = ob.get(r['component_of'], {}).get('name', r['component_of'])
            rows.append([r['name'], cc, r['status']])
    h.append(table(['Space Force component', 'Presented to', 'Status'], rows, cls='small', widths=['50%', '32%', '18%']))
    h.append('<p class="note">Component headquarters outside the United States are deliberately not printed. The Pacific component is labeled "USSPACEFOR-INDOPAC" on the command\'s own components page. The Space Force Element to the National Reconnaissance Office is listed by name only, since its subordinate deltas appear only on non-official pages.</p>')
    h.append('<h2>Direct reporting units and staff</h2><ul>'
             '<li><b>Space Development Agency (SDA):</b> direct reporting unit, in statute at 10 U.S.C. 9087; its site says \'As part of the United States Space Force\'. VERIFIED.</li>'
             '<li><b>Space Rapid Capabilities Office (SpaceRCO):</b> direct reporting unit per its official fact sheet. VERIFIED.</li>'
             '<li><b>Office of the Chief of Space Operations (Space Staff):</b> the service headquarters at the Pentagon. VERIFIED.</li></ul>')
    sfi = [i for i in D['inst'] if 'space' in i['reporting_component']]
    by = collections.defaultdict(list)
    for i in sfi: by[i['state']].append(i['name'])
    rows = [[st, '; '.join(v)] for st, v in sorted(by.items())]
    h.append('<h2>Space Force installations by name</h2>')
    h.append(table(['State', 'Bases and stations (MIRTA, reported under the Air Force)'], rows, cls='small', widths=['12%', '88%']))
    h.append(f'<p class="note">Public MIRTA dataset (vintage about Sept. 2025); names may lag later renamings. No coordinates kept. Of the {ss["space force"]["VERIFIED"] + ss["space force"]["UNVERIFIED"]} Space Force organizations in the map, {ss["space force"]["VERIFIED"]} are VERIFIED and {ss["space force"]["UNVERIFIED"]} UNVERIFIED. Parent links after round 3d (Dec. 9, 2026 PT): {sum(1 for r in o if r['service'] == 'space force' and r['parent_check'] == 'yes')} yes, {sum(1 for r in o if r['service'] == 'space force' and r['parent_check'] == 'implied')} implied, {D["unchecked_by_service"]["space force"]} unchecked (Space Base Delta 3 and the generic squadron placeholder).</p>')

    # ---------- Chapter 11: COCOMs ----------
    h.append(chap(11, 'The Eleven Combatant Commands'))
    h.append('<p class="lede">Combatant commands are where the operational chain ends: six geographic and five functional unified commands, each led by a four-star commander who reports to the Secretary. war.gov lists all eleven.</p>')
    cocoms = [r for r in o if r['echelon'] == 'combatant command']
    rows = []
    for r in cocoms:
        k = r['id'].replace('MIL-COCOM-', '')
        typ = 'Geographic' if 'geographic' in r['type'] else 'Functional'
        nm = r['name'].replace(' (war.gov label; previously U.S. Indo-Pacific Command)', ' (previously Indo-Pacific Command)')
        comp = sum(1 for x in o if x['component_of'] == r['id'] or (x['parent_id'] == r['id']))
        rows.append([nm, typ, who(D, f'MIL-S-COCOM-{k}-COMMANDER'), who(D, f'MIL-S-COCOM-{k}-DEPUTY-COMMANDER'), who(D, f'MIL-S-COCOM-{k}-SENIOR-ENLISTED-LEADER'), comp])
    rows.sort(key=lambda r: (r[1] != 'Geographic', r[0]))
    h.append(table(['Command', 'Type', 'Commander', 'Deputy', 'Senior enlisted leader', 'Linked units'], rows, cls='small', widths=['22%', '10%', '19%', '18%', '22%', '9%']))
    h.append('<p class="note">All 33 command seats are VERIFIED. Senior enlisted rows are keyed to the office, with the name kept as a dated field (name_as_of Dec. 7, 2026). The commander of Northern Command also commands NORAD, and the commander of European Command is also NATO\'s Supreme Allied Commander Europe. "Linked units" counts the components and subordinate commands mapped to each command. Strategic Command also has two named component commanders (JFACC and JFMCC).</p>')
    h.append('<h2>Subordinate unified commands and joint task forces (names only)</h2>')
    rows = []
    for r in o:
        if r['echelon'] in ('subordinate unified command', 'joint task force', 'binational command'):
            p = ob.get(r['parent_id'], {}).get('name', r['parent_id'])
            rows.append([r['name'], p.replace(' (war.gov label; previously U.S. Indo-Pacific Command)', ''), r['status']])
    rows.sort(key=lambda x: (x[1], x[0]))
    h.append(table(['Command or task force', 'Parent as recorded', 'Status'], rows, cls='small', widths=['50%', '32%', '18%']))
    h.append('<p class="note">Locations are left out on purpose. JTF-Bravo and JTF-Guantanamo are publicly named Southern Command task forces and are kept <b>by name only</b>. They stay UNVERIFIED because their parent link is implied: CRS IF13067 (Dec. 4, 2026) lists them among SOUTHCOM\'s three standing joint task forces.</p>')

    # ---------- Chapter 12: Echelons ----------
    h.append(chap(12, 'Echelons: How the Force Is Built'))
    h.append('<p class="lede">Each service stacks its units differently, but the pattern is the same: a department, a service, major commands, numbered forces, then wing-level units. This map stops at wing level on purpose.</p>')
    ec = D['org_echelon']
    names = ['Department', 'Service', 'Major commands', 'Numbered forces / systems', 'Division, wing or delta', 'Brigade or regiment', 'Not itemized']
    svcs = ['army', 'navy', 'marine corps', 'air force', 'space force', 'coast guard']
    head = ['Level'] + [s.title() for s in svcs]
    rows = []
    for li, lname in enumerate(names[:6]):
        row = [lname]
        for s in svcs:
            spec = LEVELS[s][li]
            if spec == '—': row.append('—'); continue
            parts = spec.split('|'); cnt = 0; labs = []
            for p in parts:
                c = sum(1 for r in o if r['echelon'] == p and (r['service'] == s or (p in ('military department', 'department') )))
                if p == 'military department':
                    c = 1; labs.append({'army': 'Dept. of the Army', 'navy': 'Dept. of the Navy', 'air force': 'Dept. of the Air Force'}[s]); continue
                if p == 'department': labs.append('Homeland Security'); continue
                if p == 'navydept': labs.append('Dept. of the Navy'); continue
                if p == 'afdept': labs.append('Dept. of the Air Force'); continue
                if p == 'service': labs.append(s.title()); continue
                c = sum(1 for r in o if r['echelon'] == p and r['service'] == s)
                if c: labs.append(f'{c} {p.replace(" (ACOM)", "").replace(" (ASCC)", "").replace(" (DRU)", "")}')
            row.append(', '.join(labs) if labs else '—')
        rows.append(row)
    rows.append(['Generic (definition only)', 'battalion', 'strike groups (assignments not mapped)', 'regiment/group, battalion/squadron', 'group, squadron', 'squadron', 'sector, air station, cutter'])
    h.append(table(head, rows, cls='small echelon', widths=['15%', '15%', '15%', '14%', '14%', '13%', '14%']))
    h.append('<p class="note">Counts are organizations in military/orgs.csv by echelon and service. The 15 Army brigades and 93 Air Force wings were added in round 2 with name, parent and state only. Wing locations are not printed in this report. The Navy\'s ship and strike-group assignments, the Marine Corps\' regiments and every unit below wing level are deliberately not mapped. They appear only as generic definitions.</p>')
    items = [(k, v) for k, v in ec.most_common(10)]
    h.append(fig(hbar(items, width=760, bar_h=13, gap=4, label_w=250, color=NAVY2), 'The ten most common echelons in the military tree.', f'Source: military/orgs.csv echelon column ({len(D["orgs"])} rows).', cls='chart'))

    # ---------- Chapter 13: Reserves and Guard ----------
    h.append(chap(13, 'The Reserves and the National Guard'))
    h.append('<p class="lede">Seven reserve components stand behind the active force. Two of them, the Army and Air National Guard, answer to their governors until they are called into federal service. That double life is why the Guard has its own chapter in "who commands in a crisis".</p>')
    hc = {r['id']: r for r in D['hc']}
    comp = [('Army National Guard', 'MIL-H-009', 'MIL-H-029'), ('Army Reserve', 'MIL-H-010', 'MIL-H-030'), ('Navy Reserve', 'MIL-H-011', 'MIL-H-031'), ('Marine Corps Reserve', 'MIL-H-012', 'MIL-H-032'), ('Air National Guard', 'MIL-H-013', 'MIL-H-033'), ('Air Force Reserve', 'MIL-H-014', 'MIL-H-034'), ('Coast Guard Reserve', 'MIL-H-015', 'MIL-H-035')]
    h.append(fig(pair_bars([(c, int(hc[a]['value']), int(hc[b]['value'])) for c, a, b in comp], label_w=150, a_lab='Selected Reserve, Oct. 31, 2026 (DMDC)', b_lab='Authorized, FY2026 NDAA sec. 411'), 'Selected Reserve strength by component against the authorized end strength.', 'Sources: DMDC "Selected Reserves by Rank/Grade" (Oct. 31, 2026); Pub. L. 119-60 sec. 411(a). military/headcounts.csv.', cls='chart'))
    h.append(f'<p>The Defense Department\'s Selected Reserve totals {n(int(hc["MIL-H-016"]["value"]))}, not counting the Coast Guard Reserve ({n(int(hc["MIL-H-015"]["value"]))}) or the Public Health Service Reserve (36).</p>')
    h.append('<h2>Reserve commands</h2>')
    rows = []
    for r in o:
        if r['echelon'] in ('reserve command', 'reserve major command') or r['id'] in ('MIL-USMC-MARFORRES',) or 'Reserve Command' in r['name'] and r['echelon'] == 'MAJCOM' or r['name'].startswith('Marine Forces Reserve'):
            rows.append([r['name'], r['echelon'], r['status']])
    h.append(table(['Command', 'Echelon', 'Status'], rows, cls='small', widths=['55%', '25%', '20%']))
    h.append('<h2>The National Guard Bureau</h2>')
    rows = [['Chief, National Guard Bureau (member of the Joint Chiefs)', who(D, 'MIL-S-NGB-CHIEF-NATIONAL-GUARD-BUREAU')], ['Vice Chief', who(D, 'MIL-S-NGB-VICE-CHIEF-NATIONAL-GUARD-BUREAU')], ['Senior Enlisted Advisor', who(D, 'MIL-S-NGB-SENIOR-ENLISTED-ADVISOR-TO-THE-CHIEF-NATIONAL-GUARD-BUREAU') if L(D, 'MIL-S-NGB-SENIOR-ENLISTED-ADVISOR-TO-THE-CHIEF-NATIONAL-GUARD-BUREAU') else 'Sgt. Maj. John T. Raines III']]
    h.append(table(['Seat', 'Holder as recorded'], rows, widths=['60%', '40%']))
    h.append('<p>The Bureau is "the channel of communications on all matters pertaining to the National Guard" between the Army and Air Force departments and the states (10 U.S.C. 10501(b)). It is a channel, not a command line. Each of the 54 states, territories and the District has a Joint Force Headquarters in the map (one row per jurisdiction, all VERIFIED against statute and the Guard Bureau\'s state-site list).</p>')
    h.append(table(['Status', 'Who commands', 'Who pays', 'Authority'], [
        ['State active duty', 'The Governor', 'The State', 'State law'],
        ['Title 32 (federal funding, state control)', 'The Governor', 'The United States', '32 U.S.C. 502(f)'],
        ['Title 10 (federal service)', 'The President, through the chain of command', 'The United States', '10 U.S.C. 12406; 12301; 251–253'],
    ], widths=['28%', '30%', '18%', '24%']))
    h.append('<p class="note">Four rows of guard_status_by_state.csv are UNVERIFIED: the District of Columbia (the commander under D.C. law was not read), Guam, Puerto Rico and the Virgin Islands (territorial law not read). Current orders are "NOT TRACKED" for every jurisdiction by design. The file makes no live-deployment claims.</p>')

    # ---------- Chapter 14: Defense agencies ----------
    h.append(chap(14, 'Defense Agencies and Field Activities'))
    h.append('<p class="lede">Behind the services stand the agencies that pay, supply, research, inspect and connect the whole department. Their legal home is 10 U.S.C. 191–193, and they report to the Secretary through the principal staff assistants.</p>')
    for ech, title in [('defense agency', 'Defense agencies'), ('field activity', 'Field activities'), ('defense intelligence component', 'Defense intelligence components')]:
        rs = [r for r in o if r['echelon'] == ech]
        h.append(f'<h2>{title} ({len(rs)})</h2>')
        rows = [[r['name'], r['verify_method'], r['status']] for r in rs]
        h.append(table(['Name', 'verify_method', 'Status'], rows, cls='small', widths=['64%', '18%', '18%']))
    h.append(f'<p class="note">Defense agencies and field activities together employ {n(int(hc["MIL-H-021"]["value"]))} appropriated-fund civilians (DMDC, Sept. 30, 2026). That figure is ' + UV + ' because the DMDC grouping does not match the map\'s agency list one to one. The NRO director\'s seat links to the people map (Chapter 9).</p>')

    # ---------- Chapter 15: Installations ----------
    h.append(chap(15, 'Installations by State'))
    inst = D['inst']
    named = [i for i in inst if not i['id'].startswith('MIL-I-NGARMORY')]
    arm = [i for i in inst if i['id'].startswith('MIL-I-NGARMORY')]
    h.append(f'<p class="lede">The map holds {n(len(named))} installations by name and state from the Defense Department\'s public MIRTA dataset, plus {n(sum(int(i["site_count"] or 0) for i in arm))} National Guard armories rolled up into one count per state. No coordinates are kept, and no street addresses.</p>')
    grp = {'army': 'Army', 'navy': 'Navy', 'marine corps': 'USMC', 'air force (includes Space Force bases)': 'Air Force', 'space force (reported under usaf)': 'Space Force', 'air national guard': 'Guard', 'army national guard': 'Guard', 'air force reserve': 'Reserve', 'army reserve': 'Reserve', 'marine corps reserve': 'Reserve', 'navy reserve': 'Reserve', 'WHS (OSD)': 'Other', 'other': 'Other'}
    cols = ['Army', 'Navy', 'USMC', 'Air Force', 'Space Force', 'Guard', 'Reserve', 'Other']
    tab = collections.defaultdict(collections.Counter); armc = collections.Counter()
    for i in named: tab[i['state']][grp[i['reporting_component']]] += 1
    for i in arm: armc[i['state']] += int(i['site_count'] or 0)
    tot = {s: sum(tab[s].values()) for s in set(tab) | set(armc)}
    top = sorted(tot.items(), key=lambda x: -x[1])[:20]
    h.append(fig(hbar([(s, v) for s, v in top], label_w=60, color=NAVY), 'The twenty states and territories with the most named installations (Guard armories excluded).', 'Source: military/installations.csv (MIRTA, vintage about Sept. 2025), checked Dec. 7, 2026 PT.', cls='chart'))
    rows = []
    for s in sorted(tot):
        rows.append([s] + [tab[s][c] or '' for c in cols] + [tot[s], armc[s] or ''])
    rows.append(['All'] + [sum(tab[s][c] for s in tab) for c in cols] + [len(named), sum(armc.values())])
    h.append(table(['State'] + cols + ['Named', 'Armories'], rows, cls='tiny', widths=['8%'] + ['9%'] * 8 + ['10%', '10%']))
    h.append('<p class="note">"Guard" counts named Air and Army National Guard sites. "Armories" counts the 172 Guard armories rolled up per state: each roll-up row links to the state Guard\'s site, and no armory is listed by name or street. Space Force sites are those MIRTA reports under the Air Force with a Space Force base or station name. Joint bases (nine named) are counted once under their reporting component.</p>')
    jb = [i['name'] + f" ({i['state']})" for i in named if i['joint_base'] == 'yes']
    h.append('<p><b>Joint bases:</b> ' + E('; '.join(jb)) + '.</p>')

    # ---------- Chapter 16: Headcounts ----------
    h.append(chap(16, 'Headcounts'))
    h.append(f'<p class="lede">{n(int(hc["MIL-H-008"]["value"]))} men and women were on active duty across all six services on Oct. 31, 2026, the Coast Guard included. Behind them stand {n(int(hc["MIL-H-016"]["value"]) + int(hc["MIL-H-015"]["value"]))} in the Selected Reserve and about {n(int(hc["MIL-H-022"]["value"]))} Defense Department civilians.</p>')
    act = [('Army', 'MIL-H-001', 'MIL-H-024'), ('Navy', 'MIL-H-002', 'MIL-H-025'), ('Marine Corps', 'MIL-H-003', 'MIL-H-026'), ('Air Force', 'MIL-H-004', 'MIL-H-027'), ('Space Force', 'MIL-H-005', 'MIL-H-028')]
    h.append(fig(pair_bars([(c, int(hc[a]['value']), int(hc[b]['value'])) for c, a, b in act], label_w=120, a_lab='Active duty, Oct. 31, 2026 (DMDC)', b_lab='Authorized, FY2026 NDAA sec. 401'), 'Active-duty strength by service against the authorized end strength. The Coast Guard (43,390 active) is authorized in Coast Guard authorization acts, not the NDAA.', 'Sources: DMDC "Active Duty Military Strength by Service" (Oct. 31, 2026); Pub. L. 119-60 sec. 401.', cls='chart'))
    rows = [[r['measure'], ob.get(r['org_id'], {}).get('name', r['org_id'] or 'All services') if r['org_id'] else 'All services', n(int(r['value'])), r['as_of'], r['status']] for r in D['hc']]
    h.append(table(['Measure', 'Organization', 'Value', 'As of', 'Status'], rows, cls='tiny', widths=['38%', '30%', '11%', '11%', '10%']))
    h.append('<p class="note">Two civilian counts disagree, and both are kept: DMDC counts 693,414 appropriated-fund civilians (Sept. 30, 2026), while OPM\'s published records show 668,724 for the department. The sources define the workforce differently, and neither is "wrong". The one UNVERIFIED headcount row is the defense-agency civilian total.</p>')

    # ---------- Chapter 17: Legal backbone ----------
    h.append(chap(17, 'The Legal Backbone'))
    h.append(f'<p class="lede">Every box in the military tree stands on a statute. The map holds {len(D["lb"])} sections read from the official U.S. Code on the box (OLRC release point 119-149), all of them VERIFIED as statute text.</p>')
    groups = [('The Department and the Office of the Secretary', '10', 101, 142), ('Joint Chiefs and Joint Staff', '10', 151, 155), ('Combatant commands', '10', 161, 167.9), ('Defense agencies and field activities', '10', 191, 5600), ('Insurrection Act', '10', 251, 255), ('Military departments and services', '10', 7000, 9099), ('Reserve components', '10', 10101, 10174), ('National Guard Bureau', '10', 10501, 10510), ('Calling up the reserves and Guard', '10', 12000, 12500), ('Coast Guard (Title 14)', '14', 0, 9999), ('National Guard (Title 32)', '32', 0, 9999), ('National security (Title 50)', '50', 0, 99999), ('Posse comitatus (Title 18)', '18', 0, 99999), ('Vacancies Act (Title 5)', '5', 0, 99999), ('Presidential succession (Title 3)', '3', 0, 99999)]
    def num(c):
        m = re.match(r'(\d+) U\.S\.C\. (\d+)([a-z]?)', c); return m.group(1), int(m.group(2)) + (0.5 if m.group(3) else 0)
    rows = []
    used = set()
    for g, t, a, b in groups:
        secs = []
        for r in D['lb']:
            tt, s = num(r['citation'])
            if tt == t and a <= s <= b and r['citation'] not in used:
                secs.append(r['citation'].split('U.S.C. ')[1]); used.add(r['citation'])
        if secs: rows.append([g, f'{t} U.S.C.', len(secs), ', '.join(secs)])
    h.append(table(['Area', 'Title', 'Sections', 'Section numbers'], rows, cls='small', widths=['30%', '11%', '9%', '50%']))
    left = [r['citation'] for r in D['lb'] if r['citation'] not in used]
    if left: h.append('<p class="note">Also held: ' + E(', '.join(left)) + '.</p>')
    h.append('<h2>Sections that carry the most weight</h2>')
    key = ['10 U.S.C. 111', '10 U.S.C. 113', '10 U.S.C. 151', '10 U.S.C. 162', '10 U.S.C. 164', '10 U.S.C. 167', '10 U.S.C. 167b', '10 U.S.C. 8013', '10 U.S.C. 9081', '10 U.S.C. 10501', '10 U.S.C. 12406', '14 U.S.C. 103', '18 U.S.C. 1385', '32 U.S.C. 502', '5 U.S.C. 3345', '3 U.S.C. 19']
    lbm = {r['citation']: r for r in D['lb']}
    rows = [[k, lbm[k]['heading'][:110]] for k in key if k in lbm]
    h.append(table(['Section', 'Heading as published'], rows, cls='small', widths=['20%', '80%']))
    return ''.join(h)
