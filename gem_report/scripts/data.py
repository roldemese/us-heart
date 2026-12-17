"""Load every source file for the gem report and compute the numbers it prints.
Read-only: nothing outside gem_report/ is written."""
import csv, json, re, collections, os
H = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))      # us_heart/
M = os.path.join(H, 'military')
PM = os.path.abspath(os.path.join(H, '..', 'us_people_map'))
C = collections.Counter

def rcsv(p):
    with open(p, newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f))

def md_table(path, start_marker, stop_marker=None):
    """Return rows (list of cell lists) of the first markdown table after start_marker."""
    txt = open(path, encoding='utf-8').read()
    i = txt.index(start_marker); txt = txt[i:]
    if stop_marker and stop_marker in txt: txt = txt[:txt.index(stop_marker)]
    rows = []; started = False
    for line in txt.splitlines():
        if line.startswith('|'):
            started = True
            cells = [c.strip() for c in line.strip().strip('|').split('|')]
            if set(''.join(cells)) <= set('-: '): continue
            rows.append(cells)
        elif started: break
    return rows[1:]  # drop header

D = {}
# ---------- civilian ----------
ft = json.load(open(os.path.join(H, 'federal_tree', 'federal_tree.json')))
D['ft_entries'] = ft['entries']
D['ft_status'] = C(e['status'] for e in ft['entries'])
D['ft_branch'] = C(e['branch'] for e in ft['entries'])
succ = json.load(open(os.path.join(H, 'succession', 'succession.json')))
D['succ'] = succ
D['deputies'] = md_table(os.path.join(H, 'succession', 'VACANCY_TRACKER.md'), '## B. Deputy')
D['three_A'] = md_table(os.path.join(H, 'three_branch', 'THREE_BRANCH_CONTINUITY.md'), '## A. Congress')
D['three_B'] = md_table(os.path.join(H, 'three_branch', 'THREE_BRANCH_CONTINUITY.md'), '## B. Federal courts')
D['heart_index'] = md_table(os.path.join(H, 'README.md'), '## Index')

po = rcsv(os.path.join(PM, 'orgs.csv')); pp = rcsv(os.path.join(PM, 'positions.csv')); ph = rcsv(os.path.join(PM, 'holders.csv'))
D['pm_orgs'] = len(po); D['pm_positions'] = len(pp); D['pm_holders'] = len(ph)
D['pm_org_types'] = C(o['type'] for o in po)
D['pm_appt'] = C(p['PAS/PA/SES/NA type'] or '(blank)' for p in pp)
D['pm_hstatus'] = C(h['verify_status'] or '(not yet checked)' for h in ph)
D['pm_with_headcount'] = sum(1 for o in po if o['headcount'])
D['pm_depts'] = sorted([(o['name'], int(o['headcount'] or 0), o['org_id']) for o in po if o['type'] == 'cabinet_department'], key=lambda x: -x[1])
D['pm_mildepts'] = [(o['name'], int(o['headcount'] or 0)) for o in po if o['type'] == 'military_department']
pas = [p for p in pp if p['PAS/PA/SES/NA type'] == 'PAS']
D['pm_pas'] = len(pas); D['pm_pas_cite'] = sum(1 for p in pas if p['authority/statute'].strip())
hold = {h['position_id']: h for h in ph}; pos = {p['position_id']: p for p in pp}
D['hold'] = hold; D['pos'] = pos

# ---------- military ----------
orgs = rcsv(os.path.join(M, 'orgs.csv')); leaders = rcsv(os.path.join(M, 'leaders.csv'))
inst = rcsv(os.path.join(M, 'installations.csv')); hc = rcsv(os.path.join(M, 'headcounts.csv'))
lb = rcsv(os.path.join(M, 'legal_backbone.csv')); gs = rcsv(os.path.join(M, 'guard_status_by_state.csv'))
rt1 = rcsv(os.path.join(M, 'redteam_sample.csv')); rt2 = rcsv(os.path.join(M, 'redteam_sample_round2.csv'))
reg = rcsv(os.path.join(M, 'id_registry.csv')); xw = rcsv(os.path.join(M, 'id_crosswalk.csv'))
D.update(orgs=orgs, leaders=leaders, inst=inst, hc=hc, lb=lb, gs=gs, rt1=rt1, rt2=rt2)
D['org_by_id'] = {o['id']: o for o in orgs}
D['org_status'] = C(o['status'] for o in orgs)
D['org_service_status'] = collections.defaultdict(C)
for o in orgs: D['org_service_status'][o['service']][o['status']] += 1
D['org_method'] = C(o['verify_method'] for o in orgs)
D['org_parent'] = C(o['parent_check'] for o in orgs)
D['org_echelon'] = C(o['echelon'] for o in orgs)
D['unchecked_by_service'] = C(o['service'] for o in orgs if o['parent_check'] == 'unchecked')
D['lead_status'] = C(l['status'] for l in leaders)
D['lead_named'] = sum(1 for l in leaders if l['name'].strip())
D['lead_state'] = C(l['seat_state'] for l in leaders)
D['inst_comp'] = C(i['reporting_component'] for i in inst)
D['reg_state'] = C(r.get('state', '') for r in reg); D['xw_rows'] = len(xw)
D['lb_title'] = C(r['citation'].split(' U.S.C.')[0] for r in lb)
D['gs_status'] = C(g['status'] for g in gs)
D['rt1_res'] = C(r['result'] for r in rt1); D['rt2_res'] = C(r['result'] for r in rt2)
D['pm_link_leaders'] = sum(1 for l in leaders if l['people_map_position_id'].strip())
D['pm_link_orgs'] = sum(1 for o in orgs if o['people_map_org_id'].strip())
D['person_ids'] = len({l['person_id'] for l in leaders if l['person_id'].strip()})
D['stats_mil'] = json.load(open(os.path.join(M, 'build_stats.json')))

if __name__ == '__main__':
    for k in ['ft_status','ft_branch','pm_orgs','pm_positions','pm_holders','pm_hstatus','pm_pas','pm_pas_cite','pm_with_headcount',
              'org_status','org_method','org_parent','unchecked_by_service','lead_status','lead_named','lead_state','reg_state','xw_rows',
              'lb_title','gs_status','rt1_res','rt2_res','pm_link_leaders','pm_link_orgs','person_ids']:
        print(k, D[k])
    print(len(D['deputies']), len(D['three_A']), len(D['three_B']), len(D['heart_index']))
