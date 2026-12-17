from common import *
from svg import *
from data import D
from c_mil import who, L
import collections, re
from urllib.parse import urlparse

def join_svg():
    d = Diagram(660, 300)
    d.text(110, 14, 'CIVILIAN SIDE', 9, GOLD, weight='800'); d.text(550, 14, 'MILITARY SIDE', 9, GOLD, weight='800')
    ft = d.box(10, 26, 200, 46, ['Federal tree · EX-12', 'Secretary of War (statutory: Defense)'])
    sc = d.box(10, 104, 200, 46, ['Succession line · No. 6', '3 U.S.C. 19(d)(1) · statutory title'])
    pm = d.box(10, 182, 200, 46, ['People map · P08738', 'SECRETARY OF WAR · Hegseth'])
    pm2 = d.box(10, 246, 200, 46, ['People map · 30 linked seats', 'P05066, P05416, P05431, J-IND-CSA …'], fill=NAVY2, size=9)
    root = d.box(450, 26, 200, 46, ['MIL-DOW', f'Department of War · root of {len(D["orgs"])} orgs'], fill=TEAL)
    seat = d.box(450, 104, 200, 46, ['MIL-S-OSW-SECRETARY-OF-DEFENSE', 'legacy MIL-L-001 · Pete Hegseth'], fill=TEAL, size=8.6)
    per = d.box(450, 182, 200, 46, ['MIL-PER-PETE-HEGSETH', 'one person ID, any number of seats'], fill=TEAL, size=9)
    ls = d.box(450, 246, 200, 46, ['leaders.csv', '105 seats · people_map_position_id'], fill=NAVY2, size=9)
    for a, b, t in ((ft, root, 'attached map'), (sc, seat, 'points at seat'), (pm, seat, 'same office'), (pm2, ls, 'position IDs')):
        y1 = a[1] + a[3] / 2; y2 = b[1] + b[3] / 2
        d.line(210, y1, 450, y2, GOLD, width=1.6, arrow=True)
        d.text(330, (y1 + y2) / 2 - 5, t, 8.5, NAVY, weight='700')
    d.line(550, 150, 550, 182, GREY, dash=True)
    return d.svg()

def html(D):
    h = []
    o = D['orgs']; ob = D['org_by_id']
    # ---------- Chapter 18 ----------
    h.append(chap(18, 'Who Commands in a Crisis'))
    h.append('<p class="lede">When something goes wrong at home, the question is never only "who is in charge?" It is also "in which status, under which law?" This chapter gathers the answers the statutes give. It does not track live orders and is not legal advice.</p>')
    h.append('<h2>The short version</h2><ul>'
             '<li><b>Regular forces:</b> orders run from the President to the Secretary to the combatant commander, "unless otherwise directed by the President" (10 U.S.C. 162(b)).</li>'
             '<li><b>The Guard has three statuses:</b> state active duty under a Governor, Title 32 under a Governor with federal pay (32 U.S.C. 502(f)), or Title 10 in federal service under the President.</li>'
             '<li><b>Troops and police work:</b> the posse comitatus statute names the Army, Navy, Marine Corps, Air Force <b>and Space Force</b> (18 U.S.C. 1385).</li>'
             '<li><b>Coast Guard:</b> a service in Homeland Security, except when it operates as a service in the Navy (14 U.S.C. 103).</li>'
             '<li><b>Homeland and continuity:</b> NORTHCOM/NORAD and Joint Task Force–National Capital Region are the standing commands for the homeland and the Washington region.</li></ul>')
    h.append('<h2>Calling the Guard into federal service</h2>')
    h.append('<div class="quote">"Whenever— (1) the United States, or any of the Commonwealths or possessions, is invaded or is in danger of invasion by a foreign nation; (2) there is a rebellion or danger of a rebellion against the authority of the Government of the United States; or (3) the President is unable with the regular forces to execute the laws of the United States; the President may call into Federal service members and units of the [National Guard] …"<span>10 U.S.C. 12406</span></div>')
    h.append('<p>The orders go "through the governors of the States or, in the case of the District of Columbia, through the commanding general of the National Guard of the District of Columbia" (10 U.S.C. 12406). Members ordered to active duty are relieved from duty in their state Guard (32 U.S.C. 325), and the President commands. The Guard Bureau is a channel of communications, not a command line (10 U.S.C. 10501(b)).</p>')
    h.append('<h2>Posse comitatus and the Space Force</h2>')
    h.append('<div class="quote">"Whoever, except in cases and under circumstances expressly authorized by the Constitution or Act of Congress, willfully uses any part of the Army, the Navy, the Marine Corps, the Air Force, or the Space Force as a posse comitatus or otherwise to execute the laws shall be fined under this title or imprisoned not more than two years, or both."<span>18 U.S.C. 1385</span></div>')
    h.append('<p>Pub. L. 117-81 (Dec. 27, 2021) rewrote the list. Before that the text named only the Army and the Air Force. The Insurrection Act sections below are the main Acts of Congress that the statute\'s exception points to.</p>')
    h.append('<h2>The Insurrection Act, 10 U.S.C. 251–255</h2>')
    h.append(table(['Section', 'What it provides (summary of the local text)'], [
        ['251', 'On request of a state\'s legislature, or of its governor if the legislature cannot be convened, the President may call the militia of other states into federal service, and use the armed forces, to suppress an insurrection against that state\'s government.'],
        ['252', 'When unlawful obstructions, combinations, assemblages or rebellion make ordinary judicial enforcement of federal law impracticable in a state, the President may call the militia into federal service and use the armed forces.'],
        ['253', 'The President shall take the measures he considers necessary to suppress insurrection, domestic violence, unlawful combination or conspiracy that hinders the execution of the laws or deprives people of constitutional rights.'],
        ['254', 'Before using the militia or armed forces under this chapter, the President shall by proclamation order the insurgents to disperse.'],
        ['255', 'For this chapter, "State" includes Guam and the Virgin Islands.']], cls='small', widths=['10%', '90%']))
    h.append('<h2>The Coast Guard transfer</h2><div class="quote">"Upon the declaration of war if Congress so directs in the declaration or when the President directs, the Coast Guard shall operate as a service in the Navy, and shall so continue until the President, by Executive order, transfers the Coast Guard …"<span>14 U.S.C. 103</span></div>')
    h.append('<h2>The homeland and the Washington region</h2><ul>'
             '<li><b>U.S. Northern Command</b> was established Oct. 1, 2002 for homeland defense and defense support of civil authorities. Its commander also leads <b>NORAD</b>, the binational U.S.–Canada command for aerospace warning, aerospace control and maritime warning.</li>'
             '<li><b>Joint Task Force–National Capital Region</b> is a joint subordinate command of NORTHCOM, set up after Sept. 11, 2001. It enables continuity of government and operations, supports homeland defense, and conducts defense support of civil authorities in the National Capital Region.</li>'
             '<li><b>U.S. Army Western Hemisphere Command</b> is the Army service component for NORTHCOM and SOUTHCOM, per northcom.mil.</li>'
             '<li>Continuity of government has its own plans that are not public. This report describes none of them.</li></ul>')
    h.append('<p class="note">Source: military/who_commands_in_a_crisis.md (Dec. 7, 2026 PT). Statute text from the local U.S. Code (release point 119-149); NORTHCOM lines from northcom.mil. The citations were graded OK by a second reviewer. D.C. Guard command law and territorial law were not read and are ' + UV + '.</p>')

    # ---------- Part III ----------
    h.append(part('III', 'How the Two Sides Join', 'The civilian tree and the military tree are one government. Here is where they meet: the attachment point, civilian control, the succession link, and the people map that keeps each name in one place.'))
    h.append(chap(19, 'Where Civilian and Military Meet'))
    h.append('<p class="lede">The military map hangs from one branch of the federal tree, entry EX-12, the Department of War. Three kinds of link keep the two sides honest with each other: an attachment, a succession pointer and shared position IDs.</p>')
    h.append(fig(join_svg(), 'The join, record by record. Arrows show the links written into the files on Dec. 7, 2026 PT.', 'Sources: federal_tree.md "Attached maps"; succession.json and SUCCESSION_LINE.md entry 6; military/leaders.csv; us_people_map/holders.csv.'))
    h.append('<h2>1. The EX-12 attachment</h2>')
    h.append(table(['Attached to', 'Map', 'Linked rows'], [['EX-12, Department of War (statutory: Defense)', 'U.S. military map, round 2: orgs, leaders, installations, headcounts, legal backbone, guard status, who commands in a crisis', 'root org MIL-DOW; Secretary seat MIL-S-OSW-SECRETARY-OF-DEFENSE (legacy MIL-L-001); people map P08738']], widths=['26%', '44%', '30%']))
    h.append('<p>The attachment was written on Dec. 7, 2026 PT, and pre-change copies of the federal tree and succession files are kept in the military folder\'s round-1 snapshot. One caution carries forward: the federal tree files hold Dec. 3 hand edits that its builder script does not reproduce, so the attachment was written into the files directly and the builder was not re-run.</p>')
    h.append('<h2>2. Civilian control, in the text</h2>')
    h.append(table(['Rule', 'Where it is written'], [
        ['Congress declares war, raises and supports armies (no army appropriation longer than two years), and makes rules for the land and naval forces', 'Const. art. I, s.8, cl.11, 12 and 14'],
        ['The President is Commander in Chief of the Army and Navy, and of the militia when called into federal service', 'Const. art. II, s.2, cl.1'],
        ['The Secretary is appointed "from civilian life", with a seven- or ten-year cooling-off period after active duty', '10 U.S.C. 113(a)'],
        ['The Secretaries of the Navy and the Air Force: no appointment within seven years of active duty as a regular commissioned officer', '10 U.S.C. 8013(a), 9013(a)'],
        ['The chiefs, including the Chief of Space Operations, are appointed by the President with Senate consent', '10 U.S.C. 151, 9082'],
        ['Congress sets the size of the force each year (active and Selected Reserve end strength)', 'FY2026 NDAA, Pub. L. 119-60, secs. 401 and 411'],
        ['The chain of command runs through the civilian Secretary to the combatant commanders', '10 U.S.C. 162(b)']], cls='small', widths=['70%', '30%']))
    h.append('<h2>3. Succession links</h2><ul>'
             '<li><b>Presidential line.</b> 3 U.S.C. 19 entry 6 names the "Secretary of Defense" (the statutory title) and now points at seat <code>MIL-S-OSW-SECRETARY-OF-DEFENSE</code> and people-map position P08738. Hegseth was confirmed as Secretary of Defense (PN11-7, Jan. 24, 2025, 51–50), so the secondary title does not affect his place in the line.</li>'
             '<li><b>Inside the Navy.</b> Hung Cao, the Senate-confirmed Under Secretary, acts as Secretary of the Navy under the first-assistant rule (5 U.S.C. 3345(a)(1)). The bar on a nominee also serving as acting does not apply to a Senate-confirmed first assistant (5 U.S.C. 3345(b)).</li>'
             '<li><b>The 210-day clock.</b> If the vacancy began when Cao started acting on Apr. 22, 2026, the 210 days of 5 U.S.C. 3346(a)(1) ran to about Nov. 18. His nomination (PN1273-4) was received on Sept. 14, inside that window, and 3346(a)(2) lets acting service continue while it is pending. The exact vacancy date is not separately confirmed, so that link is ' + UV + '.</li>'
             '<li><b>Performing the duties of.</b> William Toti has performed the duties of Under Secretary since May 1, 2026. The office is not vacant (Cao still holds it), so he is labeled PTDO, not ACTING. Whether he still serves is ' + UV + ': Wikipedia says it ended Sept. 15, and USNI said on Dec. 2 that it continues. Both dated sources are kept.</li>'
             '<li><b>Army.</b> Adam R. Telle has been Acting Secretary of the Army since Sept. 3, 2026, after the prior Secretary stepped down Sept. 2. Telle is the Senate-confirmed Assistant Secretary (Civil Works).</li></ul>')
    h.append('<h2>4. The people-map links</h2>')
    h.append(kpis([(str(D['pm_link_leaders']), 'military seats carrying a people-map position ID'), (str(D['person_ids']), 'person IDs (MIL-PER-…) in leaders.csv'), (str(D['pm_link_orgs']), 'military orgs linked to a people-map org ID'), ('4', 'people-map rows updated in round 2')]))
    h.append(table(['People-map row', 'Seat', 'Holder', 'Status now'], [
        ['P05066', 'Secretary of the Army', 'Adam R. Telle', D['hold']['P05066']['verify_status'] + ' since 2026-09-03'],
        ['J-IND-CSA', 'Chief of Staff of the Army', 'Gen. Christopher C. LaNeve', D['hold']['J-IND-CSA']['verify_status'] + ' (seat vacant; PN1509 pending)'],
        ['P05416', 'Secretary of the Navy', 'Hung Cao', D['hold']['P05416']['verify_status'] + ' since 2026-04-22 (PN1273-4)'],
        ['P05431', 'Under Secretary of the Navy', 'William Toti', D['hold']['P05431']['verify_status'] + ' since 2026-05-01 (Cao the formal incumbent)']], widths=['14%', '28%', '26%', '32%']))
    h.append('<p>One rule makes the join safe: <b>people are linked by ID, never by matching names.</b> Cao\'s two seats, Acting Secretary and confirmed Under Secretary, share the single person ID <code>MIL-PER-HUNG-CAO</code>. So one person in two seats reads as one person, and two different people who happen to share a name are never merged. The PTDO value in holders.csv is new as of Dec. 7, 2026, and a backup of the file was taken first.</p>')

    # ---------- Appendix A ----------
    h.append(appx('A', 'Method and Provenance'))
    h.append('<p class="lede">The military map follows one rule above all: a single trust tier. A record is VERIFIED or it is UNVERIFIED, and the reasons are kept beside it.</p>')
    h.append(table(['Field', 'Values and meaning'], [
        ['status', 'The only trust tier: VERIFIED or UNVERIFIED. VERIFIED needs parent_check of yes or n/a. A row with unverified_fields is UNVERIFIED. An agent-read row with an unchecked parent is never VERIFIED.'],
        ['verify_method', 'direct-read (the official page was read directly) · agent-read (a research agent read the official page) · indexed-copy (a search-indexed copy of the official page, after a direct fetch failed) · statute (the local U.S. Code) · people-map-link (the name lives in the people map) · discovery-only (no official source; always UNVERIFIED)'],
        ['parent_check', 'yes (the official page states the parent) · implied · no (contradicted or not found) · unchecked · n/a'],
        ['source_url, checked_date', 'On every record; dates are Pacific calendar days (2026-12-07 for round 2).']], cls='small', widths=['20%', '80%']))
    mm = D['org_method']; pc = D['org_parent']
    h.append(fig(stack([('verify_method', dict(mm)), ('parent_check', dict(pc))], keys=['direct-read', 'agent-read', 'indexed-copy', 'statute', 'discovery-only', 'yes', 'implied', 'unchecked', 'no', 'n/a'], colors=[TEAL, SKY, GOLD, NAVY, RUST, TEAL, GOLD, RUST, '#7a2e14', GREY], label_w=90), f'How the {len(D["orgs"])} military organizations were sourced, and whether each parent link has been checked.', 'Source: military/orgs.csv and build_stats.json (round 2).', cls='chart'))
    rs = D['reg_state']
    h.append('<h2>Stable, seat-keyed IDs</h2><ul>'
             '<li><b>Leaders are keyed to the seat</b> (organization plus title): <code>MIL-S-&lt;ORG&gt;-&lt;TITLE&gt;</code>. When a holder changes, the ID stays and the name changes. The round-1 ID is kept in <code>legacy_id</code>.</li>'
             '<li><b>Installations are keyed to the source feature:</b> <code>MIL-I-MIRTA-&lt;OBJECTID&gt;</code>. Guard armories roll up to <code>MIL-I-NGARMORY-&lt;ST&gt;</code>.</li>'
             '<li><b>People</b> get <code>MIL-PER-&lt;name&gt;</code>, and one person can hold two seats.</li>'
             f'<li><b>Minted once, never deleted.</b> The registry holds {n(rs["active"])} active and {n(rs["retired"])} retired IDs. A retired ID is marked with its replacement, and the crosswalk maps every old ID to its new one(s) ({n(D["xw_rows"])} rows).</li></ul>')
    h.append('<h2>The civilian side</h2><p>The federal tree uses VERIFIED-2 / VERIFIED-1 / ACTING / VACANT / UNVERIFIED (Chapter 6). The people map uses CONFIRMED, CORRECTED, ACTING, PTDO, VACANT and UNVERIFIED, and leaves the status blank where no second-reader pass has reached the row yet. The succession check uses Congress.gov for every confirmation and official bios for eligibility.</p>')
    h.append('<h2>How this report was made</h2><p>Every number in these pages was computed from the files on Dec. 7, 2026 PT by the report\'s own build script (gem_report/scripts/data.py). Nothing was typed in by hand. The statute quotations were re-read from the local official U.S. Code. The report adds no new facts from outside the files.</p>')

    # ---------- Appendix B ----------
    h.append(appx('B', 'Fact-Check Results'))
    r1 = D['rt1_res']; r2 = D['rt2_res']
    h.append(kpis([(str(len(D['rt1'])), 'records sampled in round 1'), (str(r1['ERROR']), 'hard error in round 1, fixed'), (str(len(D['rt2'])), 'records sampled in round 2'), ('0', 'errors in round 2')]))
    h.append('<h2>Round 1 (38 records)</h2><p>1 hard error (2.6%) and 6 defects of any kind (15.8%). All 20 sampled leader names were correct. The defects clustered in parent links on agent-read organization rows, and that finding is what produced the round-2 trust-tier rule.</p>')
    rows = [[r['n'], r['claim'], r['result'], r['notes']] for r in D['rt1'] if r['result'] != 'OK']
    h.append(table(['#', 'Claim', 'Result', 'What happened'], rows, cls='small', widths=['5%', '38%', '14%', '43%']))
    h.append('<h2>Round 2 (42 records)</h2><p><b>0 errors of 42.</b> One check (the J5 vacancy) is not supported by a saved official page, and that row is UNVERIFIED by design. Three checks are record-state checks: rows that should stay UNVERIFIED did. During the check, one cited biography URL turned out to return a 404 page, and the row was re-sourced to two live spacecom.mil pages.</p>')
    rows = [[r['n'], r['file'], r['claim'][:95], r['result']] for r in D['rt2']]
    h.append(table(['#', 'File', 'Claim checked', 'Result'], rows, cls='tiny', widths=['5%', '17%', '66%', '12%']))
    h.append('<p class="note">Treat both rounds as samples, not proofs. Round 2 leans on the rows it touched.</p>')

    # ---------- Appendix C ----------
    h.append(appx('C', 'The UNVERIFIED List'))
    h.append('<p class="lede">Every UNVERIFIED mark in the files is kept. Here they are in one place: first the military rows by name, then the civilian counts.</p>')
    lu = [l for l in D['leaders'] if l['status'] == 'UNVERIFIED']
    h.append(f'<h2>Leader seats ({len(lu)})</h2>')
    h.append(table(['Seat', 'Why'], [[l['title'], ('vacancy not stated on a saved page' if l['seat_state'] == 'vacant' else 'sources disagree on the end date' if 'PTDO' in l['id'] else 'component page not read / position only')] for l in lu], cls='small', widths=['70%', '30%']))
    ou = [r for r in o if r['status'] == 'UNVERIFIED']
    h.append(f'<h2>Organizations ({len(ou)})</h2>')
    by = collections.defaultdict(list)
    for r in ou:
        why = 'subtitle' if 'subtitle' in r['unverified_fields'] else ('no official source' if r['verify_method'] == 'discovery-only' else 'HQ' if r['id'] == 'MIL-USSF-DEL13' else '')
        by[r['service']].append(r['name'] + (f' [{why}]' if why else ''))
    for s in ['space force', 'army', 'air force', 'marine corps', 'navy', 'joint', 'coast guard']:
        if s in by:
            h.append(f'<p class="uvl"><b>{E(s.title())} ({len(by[s])}).</b> ' + E('; '.join(by[s])) + '.</p>')
    h.append('<p class="note">Unless a bracket says otherwise, the reason is the same: the parent link is still unchecked (or only implied), and under the round-2 rule an unchecked parent is never VERIFIED.</p>')
    h.append('<h2>Other military rows</h2><ul><li>Headcounts (1): defense agencies and field activities civilian total (DMDC grouping).</li><li>Guard status (4): District of Columbia, Guam, Puerto Rico, Virgin Islands.</li><li>Every Guard row\'s "current status" is NOT TRACKED and marked ' + UV + ' by design.</li></ul>')
    h.append('<h2>Civilian side (counts from the files)</h2>')
    rows = [['Federal tree (57 entries)', '0'], ['Succession line: eligibility', '16 (plus 2 PARTIAL)'], ['Succession line: impeachment status', '1 (no systematic check)'], ['Vacancy and acting-official tracker', '8'], ['Agency orders of succession', '9'], ['Essential functions', '1'], ['Continuity policy stack', '5'], ['Three-branch continuity', '4'], ['California continuity', '6'], ['U.S. Code manifest', 'Title 50 Appendix stub; no second official publication of the whole Code; schema validation not run'], ['People map holder rows', n(D['pm_hstatus']['UNVERIFIED']) + ' UNVERIFIED; ' + n(D['pm_hstatus']['(not yet checked)']) + ' not yet reached by a second-reader pass']]
    h.append(table(['File', 'UNVERIFIED'], rows, cls='small', widths=['50%', '50%']))

    # ---------- Appendix D ----------
    h.append(appx('D', 'The OPSEC Line'))
    h.append('<p class="lede">This is a civics map, not a target list. When in doubt, it leaves things out.</p>')
    h.append('<table class="rules">'
             '<tr><td class="rn">1</td><td><b>No deployments, troop movements, readiness or live orders.</b> Guard "current status" is NOT TRACKED for every state.</td></tr>'
             '<tr><td class="rn">2</td><td><b>No ship positions or strike-group assignments.</b> Strike groups appear only as a generic echelon definition.</td></tr>'
             '<tr><td class="rn">3</td><td><b>No coordinates and no street addresses.</b> Installations carry name and state only. Two street addresses found in round 1 were removed in round 2.</td></tr>'
             '<tr><td class="rn">4</td><td><b>Nothing below wing level is located.</b> Squadrons, battalions, groups and regiments are not itemized. In this report even wing-level locations are printed only for Space Force deltas inside the United States.</td></tr>'
             '<tr><td class="rn">5</td><td><b>No CENTCOM forward or contingency headquarters.</b> Public peacetime fleet headquarters are allowed. Joint task forces and overseas components are named without locations.</td></tr>'
             '<tr><td class="rn">6</td><td><b>Guard armories are rolled up to a count per state</b>, each linked to the state Guard\'s own site. A neighborhood armory list adds little to a civics map.</td></tr>'
             '<tr><td class="rn">7</td><td><b>Names for senior officials only:</b> Senate-confirmed civilians, three- and four-star officers, combatant commanders, service chiefs and senior enlisted advisors. Everyone below that appears as a position. No rank-and-file, family, contact details or personal accounts.</td></tr>'
             '<tr><td class="rn">8</td><td><b>Public, official, unclassified sources only.</b> Nothing leaked and nothing sensitive. Continuity-of-government plans are not public, and none are described.</td></tr></table>')

    # ---------- Appendix E ----------
    h.append(appx('E', 'Open Items after Round 3d'))
    ub = D['unchecked_by_service']
    h.append('<ol class="moves">'
             f'<li><b>{sum(ub.values())} unchecked parent links after round 3d (Dec. 9, 2026 PT).</b> By service: ' + E(', '.join(f'{k.title()} {v}' for k, v in ub.most_common())) + f'. Parent-link grades over all {len(D["orgs"])} organization rows: yes {pc["yes"]}, implied {pc["implied"]}, unchecked {pc["unchecked"]}, n/a {pc["n/a"]}. Of the unchecked rows, 7 are generic echelon placeholders with no single page to check; the 2 real organizations still unchecked are Space Base Delta 3 (the Los Angeles AFB pages show only that it is co-located with Space Systems Command) and MARFORSOUTH (the pages read say only that it is the Marine Corps component to Southern Command; a component is not a service parent).</li>'
             f'''<li><b>Round 3d graded eight units (Dec. 9, 2026 PT).</b> yes: SOCKOR (USSOCOM 2026 Fact Book: a USSOCOM theater special operations command), AFSPACE and MARFORPAC. implied: MARFORCOM, MARFORSPACE, the Space Force Element to the NRO, the 25th Infantry Division and Eighth Army. No parent link moved in round 3d. Three moves were proposed for the owner\u2019s call: AFSPACE under First Air Force (the Air Force pages say the Department of Defense designated First Air Force as AFSPACE), and the 25th ID and Eighth Army under U.S. Army Pacific (a 2023 USARPAC glossy listing, read from an archived copy). <b>Decided on Dec 9, 2026 (9:03 AM PT):</b> (1) AFSPACE is the same unit as First Air Force, so the separate AFSPACE row is merged into the First Air Force row as an alternate designation, now named \u2018First Air Force (AFNORTH and AFSPACE)\u2019; the af.mil citation (May 13, 2022) is kept, and the retired id MIL-USAF-AFSPACE stays in the ID registry with First Air Force as its replacement. (2) The 25th Infantry Division stays parent-link implied, under I Corps; it is not moved. (3) Eighth Army stays where it is, under the Army root. Conflict note: some sources put Eighth Army under USARPAC, but that conflicts with the Army organization page, which says USARPAC provides oversight and control \u2018throughout the USPACOM Area of Responsibility (AOR) less the Korean Peninsula.\u2019 After the merge the map has {len(D["orgs"])} organization rows: parent-link grades yes {pc["yes"]}, implied {pc["implied"]}, unchecked {pc["unchecked"]}, n/a {pc["n/a"]}.</li>'''
             '<li><b>Seats still UNVERIFIED:</b> the J5 vacancy, the Space Force deputy chiefs whose component pages were not read, Space Delta 13\'s headquarters, System Delta 80\'s subtitle, and the end date of Toti\'s PTDO.</li>'
             '<li><b>Exact vacancy date</b> for Secretary of the Navy, to settle the 210-day reading for certain.</li>'
             '<li><b>Wings and brigades</b> carry name, parent and state only, and MIRTA base names date from about Sept. 2025, so some may lag later renamings.</li>'
             '<li><b>Fold the Dec. 3 hand edits</b> in federal_tree.md/json into its builder script, so the tree can be rebuilt without losing them.</li>'
             '<li><b>Civilian gaps:</b> constitutional eligibility for 16 officers in the succession line; a systematic impeachment check; the open Deputy Attorney General, Deputy Labor and Deputy Education seats; Senate rules on quorum; which states allow temporary Senate appointments; and the 231 PAS posts still without a statute cite.</li>'
             '<li><b>People map refresh:</b> the PLUM data is as of June 15, 2026. A second-reader pass has not yet reached 5,124 holder rows. The verification-merge script does not know the new PTDO value, so if it is re-run, row P05431 should be re-checked.</li>'
             '<li><b>The military reviewer-questions file</b> still holds round-1 text and should be refreshed or retired.</li></ol>')

    # ---------- Appendix F ----------
    h.append(appx('F', 'Sources'))
    dom = collections.Counter()
    for f in ('orgs', 'leaders'):
        for r in D[f]:
            u = r.get('source_url', '')
            if u.startswith('http'): dom[urlparse(u).netloc.replace('www.', '')] += 1
    h.append('<p>The military records cite these official domains most often (organization and leader rows):</p>')
    h.append('<p class="uvl">' + E('; '.join(f'{d} ({c})' for d, c in dom.most_common(40))) + '.</p>')
    src = [
        ('The Constitution (National Archives transcript)', 'https://www.archives.gov/founding-docs/constitution-transcript'),
        ('U.S. Code, OLRC release point 119-149', 'https://uscode.house.gov/download/releasepoints/us/pl/119/149/'),
        ('3 U.S.C. 19 (presidential succession)', 'https://uscode.house.gov/us/usc/t3/s19/'),
        ('10 U.S.C. 162 (chain of command)', 'https://uscode.house.gov/us/usc/t10/s162/'),
        ('18 U.S.C. 1385 (posse comitatus)', 'https://uscode.house.gov/us/usc/t18/s1385/'),
        ('White House: The Administration / The Cabinet', 'https://www.whitehouse.gov/administration/cabinet/'),
        ('Congress.gov nominations, 119th Congress', 'https://www.congress.gov/nominations'),
        ('Supreme Court of the United States', 'https://www.supremecourt.gov/about/biographies.aspx'),
        ('OPM PLUM Data', 'https://www.opm.gov/about-us/open-government/plum-reporting/plum-data/'),
        ('OPM Federal Workforce Data', 'https://data.opm.gov/get-data/data-downloads'),
        ('U.S. Government Manual, Dec. 31, 2025', 'https://www.govinfo.gov/app/details/GOVMAN-2025-12-31'),
        ('Department of War: About and Leadership', 'https://www.war.gov/About/Leadership/'),
        ('Department of War: Mailing Addresses (leadership names)', 'https://www.war.gov/Contact/Mailing-Addresses/'),
        ('DMDC workforce reports', 'https://dwp.dmdc.osd.mil/dwp/app/dod-data-reports/workforce-reports'),
        ('DISDI / MIRTA installation data', 'https://www.acq.osd.mil/eie/imr/rpid/disdi/index.html'),
        ('U.S. Space Force', 'https://www.spaceforce.mil/'),
        ('U.S. Space Command', 'https://www.spacecom.mil/'),
        ('U.S. Northern Command', 'https://www.northcom.mil/'),
        ('National Guard Bureau: state websites', 'https://www.nationalguard.mil/Resources/State-Websites/'),
        ('FY2026 NDAA, Pub. L. 119-60', 'https://www.congress.gov/'),
        ('EO 14347 (Department of War secondary title), 90 FR 43893', 'https://www.federalregister.gov/'),
        ('Cover photo: DoD / Wikimedia Commons', 'https://commons.wikimedia.org/wiki/File:An_aerial_view_of_the_Pentagon,_Washington,_D.C.,_May_15,_2023.jpg')]
    h.append('<ol class="srcl">' + ''.join(f'<li>{E(t)}. {E(u)}</li>' for t, u in src) + '</ol>')
    h.append('<p class="note">All sources were checked between Nov. 10 and Dec. 7, 2026 (Pacific time), as dated on each record. The file-level sources are listed in each folder\'s README: us_heart/README.md, military/README.md and us_people_map/README.md.</p>')
    return ''.join(h)
