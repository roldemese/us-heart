from common import *
from svg import *
import re

def strip_md(s):
    s = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', s)
    return s.replace('**', '').replace('<br>', '; ').replace('`', '')

def dept_short(office):
    return office.split(' — ')[-1] if ' — ' in office else office

def opm_for(D, dept):
    key = dept.lower().replace('(statutory name: department of defense)', '').strip()
    for name, hc, oid in D['pm_depts']:
        nm = name.lower()
        if 'war' in key and 'secretary of war' in nm: return hc
        if nm == key: return hc
    return None

def three_branch_svg():
    d = Diagram(660, 300)
    c = d.box(220, 6, 220, 40, ['The Constitution', 'Preamble, Articles I–VII, 27 Amendments'], fill=GOLD, color=NAVY)
    L = d.box(14, 92, 200, 50, ['Congress', 'Article I · legislative'])
    X = d.box(230, 92, 200, 50, ['The President', 'Article II · executive'])
    J = d.box(446, 92, 200, 50, ['The Federal Courts', 'Article III · judicial'])
    for b in (L, X, J): d.elbow(c, b)
    l1 = d.box(14, 172, 96, 44, ['House', 'Speaker + 4 leaders'], fill=LIGHT, color=NAVY, size=9)
    l2 = d.box(118, 172, 96, 44, ['Senate', 'VP presides + 5 leaders'], fill=LIGHT, color=NAVY, size=9)
    x1 = d.box(230, 172, 96, 44, ['Vice President', 'and EOP'], fill=LIGHT, color=NAVY, size=9)
    x2 = d.box(334, 172, 96, 44, ['15 departments', '+ agencies'], fill=LIGHT, color=NAVY, size=9)
    j1 = d.box(446, 172, 200, 44, ['Supreme Court', '9 justices · any 6 are a quorum'], fill=LIGHT, color=NAVY, size=9)
    for a, b in ((L, l1), (L, l2), (X, x1), (X, x2), (J, j1)): d.elbow(a, b)
    m = d.box(334, 246, 96, 44, ['Department of War', 'see Part II'], fill=TEAL, size=9)
    d.elbow(x2, m)
    d.text(560, 268, 'Courts of appeals and district courts', 9, GREY)
    d.text(560, 281, 'continue under 28 U.S.C. (not itemized)', 9, GREY)
    d.line(560, 216, 560, 256, GREY, dash=True)
    return d.svg()

def html(D):
    h = []
    h.append(part('I', 'The Civilian Side', 'The Constitution, the three branches, the executive departments and agencies, the people who hold the key seats today, the line of succession, and how each record was checked.'))
    E_ = D['ft_entries']
    # ---------- Chapter 1 ----------
    h.append(chap(1, 'The Constitutional Root and the Three Branches'))
    h.append('<p class="lede">The tree starts where the government starts: with the Constitution. Article I creates Congress, Article II the President, and Article III the federal courts. Every civilian record in this report hangs from one of those three branches.</p>')
    h.append(fig(three_branch_svg(), 'The civilian tree at the top level, as recorded in <code>federal_tree.json</code> (57 entries, checked Dec. 2–3, 2026 PT).', 'Source: federal_tree/federal_tree.md; constitution/constitution.md (verified against archives.gov, senate.gov and GPO).'))
    h.append('<p>The constitutional root is a full verified copy of the Constitution (Preamble, Articles I–VII and all 27 Amendments), taken from archives.gov and compared word for word against senate.gov and GPO. Amendment XX sets terms, and Amendment XXV covers presidential vacancy and disability.</p>')
    h.append('<h2>Congress: leadership as recorded</h2>')
    rows = [[e['id'], e['office'], e['holder'], e['status']] for e in E_ if e['branch'] == 'Legislative']
    rows.sort(key=lambda r: r[0])
    h.append(table(['ID', 'Office', 'Holder', 'Status'], rows, widths=['9%', '41%', '32%', '18%']))
    h.append('<h2>The Supreme Court</h2>')
    rows = [[e['id'], e['office'], e['holder'], e['status']] for e in E_ if e['branch'] == 'Judicial']
    h.append(table(['ID', 'Seat', 'Justice', 'Status'], rows, widths=['9%', '41%', '32%', '18%']))
    h.append('<p class="note">All nine seats are filled per supremecourt.gov (checked Dec. 2, 2026 PT). Each justice is VERIFIED-2: two separate official pages agree.</p>')
    h.append('<h2>How Congress and the courts keep working</h2>')
    h.append('<p>The continuity file for the other two branches records 14 VERIFIED rules and 4 open or UNVERIFIED points. The highlights, in plain words:</p>')
    rows = []
    for r in D['three_A'] + D['three_B']:
        num, rule, what, src = r[0], strip_md(r[1]), strip_md(r[2]), strip_md(r[3])
        st = strip_md(r[4]) if len(r) > 4 and r[4] else 'VERIFIED' if src != '—' else 'UNVERIFIED'
        if len(what) > 260: what = what[:257].rsplit(' ', 1)[0] + '…'
        rows.append([num, rule, what, src, st])
    h.append(table(['#', 'Rule', 'What it says', 'Source', 'Status'], rows, cls='small', widths=['5%', '17%', '48%', '17%', '13%']))
    h.append('<p class="note">Row A5 (2 U.S.C. 8(b)) carries no status mark in the source table. Its source is the statute itself, so it is shown as VERIFIED here, in line with the file\'s count of 14 VERIFIED rows. Source: three_branch/THREE_BRANCH_CONTINUITY.md, checked Dec. 3, 2026 PT.</p>')

    # ---------- Chapter 2 ----------
    h.append(chap(2, 'The Executive Departments and Agencies'))
    h.append('<p class="lede">Fifteen executive departments sit under the President, alongside the cabinet-level agencies and the Executive Office of the President. This chapter lists who leads each one today, how well the record is sourced, and how many civilians work there.</p>')
    rows = []
    for e in E_:
        if e['group'] != 'Cabinet department': continue
        dept = dept_short(e['office']); hc = opm_for(D, dept)
        sec = e['office'].split(' — ')[0]
        rows.append([dept.replace(' (statutory name: Department of Defense)', ' (statutory: Defense)'), sec.replace(' (statutory title: Secretary of Defense)', ' (statutory: Secretary of Defense)'), e['holder'], e['status'], n(hc) if hc else '—'])
    h.append(table(['Department', 'Head', 'Holder', 'Status', 'OPM civilians'], rows, cls='small', widths=['27%', '27%', '18%', '12%', '16%']))
    h.append('<p class="note">Holders: federal_tree.json, checked Dec. 2–3, 2026 PT (whitehouse.gov Cabinet page plus each department\'s own site). Civilian headcounts: OPM Federal Workforce Data, employment snapshot as of Sept. 30, 2026, as carried in the people map. The Department of War figure is the total for the department, including the civilians of the three military departments. Intelligence agencies and some other employers are not in the OPM file.</p>')
    items = [(dept_short(e['office']).replace('Department of ', '').replace(' (statutory name: Department of Defense)', ''), opm_for(D, dept_short(e['office'])) or 0) for e in E_ if e['group'] == 'Cabinet department']
    items.sort(key=lambda x: -x[1])
    h.append(fig(hbar(items, label_w=190, color=NAVY2), 'Civilian employees by executive department, OPM published records as of Sept. 30, 2026.', 'Source: us_people_map/orgs.csv headcount column (OPM EHRI status file employment_202609_1, published Nov. 4, 2026).', cls='chart'))
    h.append('<h2>Cabinet-level offices and key agencies</h2>')
    rows = [[e['id'], dept_short(e['office']), e['office'].split(' — ')[0], e['holder'], e['status']] for e in E_ if e['group'] == 'Cabinet-level / key agency']
    h.append(table(['ID', 'Agency', 'Office', 'Holder', 'Status'], rows, cls='small', widths=['8%', '30%', '30%', '17%', '15%']))
    h.append('<h2>Key public-health seats (HHS)</h2>')
    rows = [[e['id'], e['office'], e['holder'], e['status']] for e in E_ if e['group'].startswith('Key agencies')]
    h.append(table(['ID', 'Office', 'Holder', 'Status'], rows, cls='small', widths=['8%', '50%', '27%', '15%']))
    h.append('<p class="note">The Surgeon General and the SAMHSA Assistant Secretary seats are VACANT per hhs.gov, and the FDA Commissioner is ACTING (checked Dec. 2, 2026 PT). The White House Chief of Staff, the U.N. Ambassador, independent commissions and the Federal Reserve are outside the 57-entry tree. The people map covers many of them (Chapter 5).</p>')

    # ---------- Chapter 3 ----------
    h.append(chap(3, 'Key Seats and Holders'))
    h.append('<p class="lede">Behind every Secretary stands a first assistant, and under the Vacancies Act (5 U.S.C. 3345(a)(1)) and the department statutes, that deputy is the default acting head. This is the bench, seat by seat.</p>')
    h.append('<h2>Deputy seats recorded in the federal tree</h2>')
    rows = [[e['id'], e['office'], e['holder'], e['status']] for e in E_ if e['group'] == 'Deputies']
    h.append(table(['ID', 'Office', 'Holder', 'Status'], rows, cls='small', widths=['8%', '50%', '27%', '15%']))
    h.append('<h2>First assistants in the departments of the succession line</h2>')
    rows = []
    for r in D['deputies']:
        rows.append([strip_md(r[0]), strip_md(r[1]), strip_md(r[2]), strip_md(r[3])])
    h.append(table(['Department', 'Deputy or first assistant', 'Status', 'Evidence'], rows, cls='small', widths=['13%', '30%', '37%', '20%']))
    h.append('<p class="note">Source: succession/VACANCY_TRACKER.md, checked Dec. 3, 2026 PT, from Congress.gov nomination records. "Confirmed" means confirmed on that date. Whether each deputy still serves today was not re-checked for every seat.</p>')
    h.append('<h2>Recent changes worth knowing</h2><ul>'
             '<li><b>Three Cabinet officers in the line were confirmed in 2026</b> after a predecessor left: Mullin at Homeland Security (PN858, Mar. 23), Blanche as Attorney General (PN1078, Aug. 8) and Sonderling at Labor (PN1129, Sept. 30).</li>'
             '<li><b>Two deputy seats opened as a result.</b> The Deputy Attorney General and Deputy Secretary of Labor seats show no new nomination and are marked ' + UV + ' / likely open.</li>'
             '<li><b>The Secretary of Labor is also Acting Director</b> of the Office of Government Ethics (designated June 2026, per dol.gov).</li>'
             '<li><b>"Secretary of War" is a secondary title.</b> EO 14347 (Sept. 5, 2025) sec. 2(e) keeps the statutory names controlling "until changed subsequently by the law". 3 U.S.C. 19 and 10 U.S.C. 113 still read "Secretary of Defense".</li></ul>')

    # ---------- Chapter 4 ----------
    h.append(chap(4, 'The Line of Succession'))
    h.append('<p class="lede">If the presidency falls vacant, 3 U.S.C. 19 sets the order: the Vice President, then the Speaker, then the President pro tempore, then the fifteen Secretaries in the order the statute names them. That order mostly follows when each department was created, but it keeps the old Cabinet ranking at the top, so Treasury (Sept. 2, 1789) comes before War (Aug. 7, 1789). Today every Cabinet seat in that line is held by a Senate-confirmed officer, so no one is skipped.</p>')
    lad = ['<div class="ladder">']
    for l in D['succ']['line']:
        conf = l['confirmation_status']
        cs = 'Elected office: confirmation does not apply' if conf == 'N/A' else conf
        el = l.get('eligibility', '')
        office = l['office']
        if office.startswith('Secretary of Defense'): office = 'Secretary of Defense (secondary title: Secretary of War)'
        lad.append(f'<div class="rung"><div class="rn">{l["order"]}</div><div class="rb"><b>{E(office)}</b> · {E(l["holder"])}'
                   f'<span class="rs">Confirmation: {uvize(cs)} · Eligibility: {uvize(el)}</span></div></div>')
    lad.append('</div>')
    h.append(''.join(lad))
    h.append('<p class="note">Source: succession/succession.json and SUCCESSION_LINE.md, checked Dec. 3, 2026 PT. 3 U.S.C. 19 read at OLRC release point 119-149. Its amendment notes end with Pub. L. 109-177 (Mar. 9, 2006), which added the Secretary of Homeland Security.</p>')
    h.append('<h2>What the statute requires</h2><ul>'
             '<li>Before a Cabinet officer can act as President, the officer must be <b>eligible under the Constitution</b> (natural-born citizen, at least 35, 14 years a resident; Art. II, s.1, cl.5), <b>Senate-confirmed before the vacancy</b> (an acting Secretary is skipped), and <b>not under impeachment</b> (3 U.S.C. 19(e)).</li>'
             '<li><b>Confirmations: 15 of 15 Cabinet rows VERIFIED</b> from Congress.gov roll-call records. The first three rows are elected offices.</li>'
             '<li><b>Eligibility: 2 PARTIAL, 16 ' + UV + '.</b> Most official bios do not state birthplace and age. That gap is a gap in the record, not a finding that anyone is ineligible.</li>'
             '<li><b>Impeachment status:</b> none was found in the sources read, but no systematic check of House resolutions was run, so it stays ' + UV + '.</li>'
             '<li><b>The Secretary of Defense row</b> (No. 6) links to military seat <code>MIL-S-OSW-SECRETARY-OF-DEFENSE</code> and to people-map position P08738 (Part III).</li></ul>')
    h.append('<div class="prop"><div class="ptag">AN OPEN QUESTION ON THE RECORD</div><p>Does a Speaker pro tempore acting under House Rule I, cl. 8(b)(3) count as "the Speaker" for 3 U.S.C. 19(a)? The texts read do not settle it, and the record leaves it ' + UV + '.</p></div>')

    # ---------- Chapter 5 ----------
    h.append(chap(5, 'The People Map: What We Hold'))
    h.append('<p class="lede">The people map is the executive branch office by office: who holds each public post today, where it sits, and how many civilians work there. It is built from OPM\'s PLUM directory, White House pages, the U.S. Government Manual and the agencies\' own leadership pages.</p>')
    hs = D['pm_hstatus']
    h.append(kpis([(n(D['pm_orgs']), 'organizations in the executive tree'), (n(D['pm_positions']), 'positions, filled and vacant'), (n(D['pm_holders']), 'named holders, one row per filled post'), (n(D['pm_with_headcount']), 'organizations with an OPM civilian headcount'),
                   (n(D['pm_pas']), 'Senate-confirmed (PAS) positions'), (n(D['pm_pas_cite']), 'PAS posts with a statute cite'), (n(sum(v for k, v in hs.items() if k != '(not yet checked)')), 'holder rows checked against an official page'), ('15 + 3', 'executive departments and military departments')]))
    items = [(k, v) for k, v in D['pm_appt'].most_common() if k not in ('(blank)',)]
    lab = {'CA': 'Career SES (CA)', 'SC': 'Schedule C (SC)', 'PAS': 'Senate-confirmed (PAS)', 'XS': 'Excepted by statute (XS)', 'PA': 'Presidential, no Senate (PA)', 'TA': 'Limited-term (TA)', 'CG': 'Career GS-15 (CG)', 'SG': 'Schedule G (SG)', 'DA': 'Delegated authority (DA)', 'CONST': 'Constitutional (CONST)', 'CC': 'CC (not expanded)'}
    items = [(lab.get(k, k), v) for k, v in items]
    h.append(fig(hbar(items, label_w=200, color=TEAL), f'Positions by appointment type (OPM PLUM codes). {n(D["pm_appt"].get("(blank)", 0))} positions carry no appointment code, mostly vacant rows and organization-level entries added in later rounds.', 'Source: us_people_map/positions.csv; PLUM data as reported by agencies as of June 15, 2026, downloaded Nov. 10, 2026.', cls='chart'))
    order = ['CONFIRMED', 'CORRECTED', 'ACTING', 'PTDO', 'VACANT', 'UNVERIFIED', '(not yet checked)']
    items = [(k.title() if k[0] != '(' else 'Not yet checked', hs.get(k, 0)) for k in order]
    h.append(fig(hbar(items, label_w=140, colors=[TEAL, TEAL, GOLD, GOLD, GREY, RUST, '#9aa5b1']), 'Holder rows by verification status. CORRECTED means a later official page replaced the PLUM name. PTDO ("performing the duties of") was added on Dec. 7, 2026 as its own status for one row: the Under Secretary of the Navy seat.', 'Source: us_people_map/holders.csv, as of Dec. 7, 2026 PT.', cls='chart'))
    h.append('<h2>What else sits in the civilian files</h2>')
    rows = []
    for r in D['heart_index']:
        f = strip_md(r[0]); w = strip_md(r[1]); v = strip_md(r[2]); u = strip_md(r[3])
        if f.startswith('evidence') or f.startswith('PROPOSAL'): continue
        if len(w) > 210: w = w[:207].rsplit(' ', 1)[0] + '…'
        if len(u) > 120: u = u[:117].rsplit(' ', 1)[0] + '…'
        rows.append([f, w, v, u])
    h.append(table(['File', 'What it is', 'Verified', 'UNVERIFIED / open'], rows, cls='small', widths=['20%', '46%', '17%', '17%']))
    h.append('<p class="note">Source: us_heart/README.md index. The U.S. Code is held as a manifest at release point Pub. L. 119-149 (Nov. 23, 2026), with per-file SHA-256 hashes. The full official XML and XHTML copies (about 1.13 GB) stay on the box.</p>')

    # ---------- Chapter 6 ----------
    h.append(chap(6, 'How the Civilian Records Are Verified'))
    h.append('<p class="lede">Every civilian name carries a source and a date it was checked. Nothing is filled from memory, and anything an official page did not show is marked UNVERIFIED.</p>')
    h.append(table(['Label', 'Meaning', 'Count in the federal tree'], [
        ['VERIFIED-2', 'Two separate official .gov pages agree.', D['ft_status']['VERIFIED-2']],
        ['VERIFIED-1', 'One official .gov page (usually the whitehouse.gov Cabinet page); the agency site was unreachable or showed no name.', D['ft_status']['VERIFIED-1']],
        ['ACTING / VACANT', 'As the agency page states.', f"{D['ft_status']['ACTING']} / {D['ft_status']['VACANT']}"],
        ['UNVERIFIED', 'Not confirmed.', '0']], widths=['18%', '62%', '20%']))
    h.append('<h2>The rules</h2><table class="rules">'
             '<tr><td class="rn">1</td><td><b>Public official sources only.</b> White House, agency and department sites, Congress.gov, the Supreme Court, OPM PLUM, the U.S. Government Manual and the OLRC U.S. Code.</td></tr>'
             '<tr><td class="rn">2</td><td><b>A source and a checked date on every name and claim.</b> Dates are calendar days in Pacific time.</td></tr>'
             '<tr><td class="rn">3</td><td><b>Confirmations come only from Congress.gov records:</b> PN number, date and roll-call vote.</td></tr>'
             '<tr><td class="rn">4</td><td><b>Public positions only.</b> No addresses, phones, family or personal social accounts. Career rank-and-file staff appear only as office headcounts.</td></tr>'
             '<tr><td class="rn">5</td><td><b>Nothing invented.</b> Gaps stay blank or are marked UNVERIFIED. Names are taken as published (ALL-CAPS PLUM names were title-cased, and the originals are kept in raw/).</td></tr>'
             '<tr><td class="rn">6</td><td><b>Second-reader passes.</b> Holder rows were re-checked against agency leadership pages in separate verification passes, and every pass is kept as its own file. Later passes win on the same position, and the earlier name and source are kept.</td></tr></table>')
    h.append('<h2>Where the civilian facts come from</h2>')
    h.append(table(['Source', 'Used for', 'Checked (PT)'], [
        ['whitehouse.gov Administration and Cabinet pages', 'President, Vice President, Cabinet and cabinet-rank holders', '2026-11-10; 2026-12-02'],
        ['Department and agency leadership pages', 'Second source for Cabinet and deputy names', '2026-12-02'],
        ['Congress.gov nomination records (119th Congress)', 'Senate confirmations, PN numbers, votes, pending nominations', '2026-12-03; 2026-12-07'],
        ['house.gov, senate.gov, supremecourt.gov', 'Congressional leadership; the Court', '2026-12-02'],
        ['OPM PLUM Data (PLUM Act, 5 U.S.C. 3330f)', 'Positions and incumbents (agency data as of June 15, 2026)', '2026-11-10'],
        ['OPM Federal Workforce Data (EHRI status)', 'Civilian headcounts as of Sept. 30, 2026', '2026-11-10'],
        ['U.S. Government Manual (Dec. 31, 2025 ed.)', 'Organization tree and statutory notes', '2026-11-10'],
        ['OLRC U.S. Code, release point 119-149', '3 U.S.C. 19, the department statutes, 5 U.S.C. 3345', '2026-12-03'],
        ['archives.gov, senate.gov, GPO', 'The Constitution, compared across three official copies', '2026-12-02']], cls='small', widths=['38%', '44%', '18%']))
    return ''.join(h)
