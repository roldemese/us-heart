#!/usr/bin/env python3
"""Render military_tree.md, military_overview.mmd, space_force.mmd, legal_backbone.md, viewer.html from the CSVs."""
import csv, json, os, collections, html
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); J=lambda *p: os.path.join(ROOT,*p)
O=list(csv.DictReader(open(J('orgs.csv')))); L=list(csv.DictReader(open(J('leaders.csv'))))
I=list(csv.DictReader(open(J('installations.csv')))); H=list(csv.DictReader(open(J('headcounts.csv'))))
by={r['id']:r for r in O}; kids=collections.defaultdict(list)
pc=collections.Counter(r['parent_check'] for r in O)
grade=", ".join(f"{k} {pc[k]}" for k in ("yes","implied","unchecked","no","n/a") if pc.get(k))
for r in O: kids[r['parent_id']].append(r['id'])
lead=collections.defaultdict(list)
for l in L: lead[l['org_id']].append(l)
roots=[r['id'] for r in O if not r['parent_id']]
def mark(r): return "" if r['status']=="VERIFIED" else " **[UNVERIFIED]**"
lines=[]
def walk(i,d):
    r=by[i]; extra=[]
    if r['hq']: extra.append("HQ: "+r['hq'])
    if r['component_of']: extra.append("component of: "+r['component_of'])
    lines.append("  "*d+f"- **{r['name']}** `{i}` — {r['echelon']}; {r['legal_basis'] or 'no statute cited'}{mark(r)}"+(" ("+"; ".join(extra)+")" if extra else "")+f" [src]({r['source_url']})" if r['source_url'] else "  "*d+f"- **{r['name']}** `{i}` — {r['echelon']}{mark(r)}")
    for l in lead.get(i,[]):
        st=l['seat_state']
        who=l['name'] if l['name'] else ("VACANT" if st=='vacant' else ("people map "+l['people_map_position_id'] if l['people_map_position_id'] else "position only"))
        lines.append("  "*(d+1)+f"- _{l['title']}_ `{l['id']}`: {who}{' ('+st+')' if st in ('acting','ptdo','vacant','incumbent (acting as Secretary)') and l['name'] else ''}{'' if l['status']=='VERIFIED' else ' [UNVERIFIED]'}")
    for k in kids.get(i,[]): walk(k,d+1)
for r in roots: walk(r,0)
hdr=f"""# U.S. military map: tree view (DRAFT)

Generated from `orgs.csv` ({len(O)} orgs) and `leaders.csv` ({len(L)} seat rows) on 2026-12-07 (America/Los_Angeles; round 2).
Public, official, unclassified sources only. Names appear only for Senate-confirmed civilians, 3- and 4-star officers,
COCOM commanders, service chiefs and senior enlisted advisors. Everything else is position-only.
Each line links its source. **[UNVERIFIED]** marks anything not confirmed on an official page.
`component of:` shows the COCOM a service command presents forces to (10 U.S.C. 162).

Parent-link grades: {grade}.

Parent calls of December 9, 2026, 9:03 AM PT: AFSPACE is not a separate row. It is an alternate designation of First Air Force (AFNORTH and AFSPACE), a component of NORTHCOM and SPACECOM (af.mil, May 13, 2022). The 25th Infantry Division stays under I Corps, and that parent link is implied. Eighth Army stays under the Army root. A 2023 USARPAC brochure places Eighth Army under USARPAC, and that conflicts with the "less the Korean Peninsula" wording on army.mil/organization.

"""
GEN="""
## Generic echelons (definitions, not unit lists)

Where this round did not pull a public unit list, the map carries a generic echelon node (`MIL-GEN-*`, UNVERIFIED by design):

| Service | Echelon ladder (largest to smallest, as commonly published by the services) |
|---|---|
| Army | Army service component / ACOM → corps → division → brigade (BCT) → battalion → company → platoon → squad |
| Navy | Fleet command → numbered fleet → task force / strike group (carrier or expeditionary) → squadron → ship |
| Marine Corps | Marine Forces command → MEF → division / wing / logistics group → regiment / group → battalion / squadron |
| Air Force | MAJCOM → numbered air force → wing → group → squadron → flight |
| Space Force | Field command → delta (mission, system, launch, base, or training) → squadron |
| Coast Guard | Area → district → sector / air station / cutter |

Strike-group make-up, ship assignments and unit locations below division / wing / delta are left out on the OPSEC line (no CENTCOM forward/contingency HQs; public peacetime fleet HQs, such as Bahrain, are allowed).
"""
open(J('military_tree.md'),'w').write(hdr+"\n".join(lines)+"\n"+GEN)

# Mermaid overview
def nid(i): return i.replace('-','_')
m=["%% U.S. military overview (DRAFT, 2026-12-07 PT). Source: orgs.csv","flowchart TD"]
top=["MIL-POTUS","MIL-DOW","MIL-OSW","MIL-JCS","MIL-JS","MIL-NGB","MIL-DA","MIL-DN","MIL-DAF","MIL-USA","MIL-USN","MIL-USMC","MIL-USAF","MIL-USSF","MIL-DAG","MIL-FAG","MIL-DHS","MIL-USCG"]
top+= [r['id'] for r in O if r['id'].startswith('MIL-COCOM-') and r['parent_id']=='MIL-DOW']
for i in top:
    if i in by: m.append(f'  {nid(i)}["{by[i]["name"].split(" (")[0]}"]')
for i in top:
    if i in by and by[i]['parent_id'] in top: m.append(f"  {nid(by[i]['parent_id'])} --> {nid(i)}")
m.append("  MIL_USCG -. \"Title 14 s.103: operates as a service in the Navy in war or when the President directs\" .-> MIL_DN")
m.append("  MIL_DOW -. \"operational chain: President -> SecWar -> COCOM commanders (10 U.S.C. 162)\" .-> MIL_COCOM_CENTCOM")
open(J('military_overview.mmd'),'w').write("\n".join(m)+"\n")
# Space Force detail
s=["%% U.S. Space Force detail (DRAFT, 2026-12-07 PT). Source: orgs.csv","flowchart LR"]
def sf(i):
    for k in kids.get(i,[]):
        r=by[k]; lab=r['name'].replace('"',"'")+("<br/>(UNVERIFIED)" if r['status']!='VERIFIED' else "")
        s.append(f'  {nid(i)} --> {nid(k)}["{lab}"]'); sf(k)
s.append('  MIL_USSF["U.S. Space Force"]'); sf("MIL-USSF")
for r in O:
    if r['service']=='space force' and r['component_of']:
        c=r['component_of'].split(';')[0].split(' ')[0]
        if c in by: s.append(f'  {nid(r["id"])} -. component of .-> {nid(c)}["{by[c]["name"].split(" (")[0]}"]')
open(J('space_force.mmd'),'w').write("\n".join(s)+"\n")

# Legal backbone
LBR=list(csv.DictReader(open(J('legal_backbone.csv'))))
rows=[f"| {r['citation']} | {r['heading']} | `{r['local_path']}` | {r['source_url']} | {r['status']} |" for r in LBR]
open(J('legal_backbone.md'),'w').write("""# Legal backbone (DRAFT, round 2)

Rendered from `legal_backbone.csv` (the fifth provenance file). Section headings read 2026-12-07 PT from the local U.S. Code copy in `../us_code/xml/` (release point Pub. L. 119-149, Nov. 23, 2026).
Headings only; read the section text before relying on it. Note: 10 U.S.C. 147 was repealed by Pub. L. 119-60 (FY2026 NDAA).
The 2025 executive order lets the Department use "Department of War" and "Secretary of War" as secondary titles; the statutes below still say "Defense".

| Section | Heading (local copy) | Local path (identifier) | Official URL | Status |
|---|---|---|---|---|
"""+"\n".join(rows)+"\n")

# viewer
data=dict(orgs=O,leaders=L,installations=I,headcounts=H)
V="""<!doctype html><html><head><meta charset="utf-8"><title>U.S. military map (DRAFT)</title>
<style>body{font:14px system-ui,sans-serif;margin:16px;max-width:1200px}ul{list-style:none;padding-left:18px}li>span{cursor:pointer}
.u{color:#b00;font-weight:600}.m{color:#666;font-size:12px}.tab{margin-right:8px}table{border-collapse:collapse}td,th{border:1px solid #ccc;padding:2px 6px;font-size:12px}
.hide{display:none}input{width:320px;padding:4px}</style></head><body>
<h1>U.S. military map <small>(DRAFT, round 2, checked 2026-12-07 PT)</small></h1>
<p class="m">Public official sources only. Red = UNVERIFIED (status is the only trust tier; an unchecked parent link is never VERIFIED). OPSEC: no CENTCOM forward/contingency HQs; public peacetime fleet HQs allowed. Click a node to fold. Names only for senior public officials; others are position-only.</p>
<p><button class="tab" onclick="show('t')">Tree</button><button class="tab" onclick="show('i')">Installations</button><button class="tab" onclick="show('h')">Headcounts</button>
<input id="q" placeholder="filter (name, id, state)" oninput="f()"></p>
<div id="t"></div><div id="i" class="hide"></div><div id="h" class="hide"></div>
<script>const D=__DATA__;
const by={},kids={},ld={};D.orgs.forEach(o=>{by[o.id]=o;(kids[o.parent_id]=kids[o.parent_id]||[]).push(o.id)});D.leaders.forEach(l=>(ld[l.org_id]=ld[l.org_id]||[]).push(l));
const esc=s=>(s||'').replace(/[&<>]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;'}[c]));
function node(id){const o=by[id];let h=`<li data-k="${esc((o.name+' '+o.id+' '+o.hq).toLowerCase())}"><span class="${o.status!='VERIFIED'?'u':''}" onclick="this.parentNode.querySelector('ul')&&this.parentNode.querySelector('ul').classList.toggle('hide')">${esc(o.name)}</span> <span class="m">${esc(o.echelon)} · ${esc(o.legal_basis)} ${o.hq?'· HQ '+esc(o.hq):''} ${o.component_of?'· component of '+esc(o.component_of):''} · <a href="${esc(o.source_url)}" target="_blank">src</a> · ${o.verify_method} · parent: ${o.parent_check}</span>`;
(ld[id]||[]).forEach(l=>{h+=`<div class="m">&nbsp;&nbsp;▸ ${esc(l.title)}: ${esc(l.name&&!l.name.startsWith('(')?l.name:(l.seat_state=='vacant'?'VACANT':(l.people_map_position_id?'see people map '+l.people_map_position_id:'position only')))}${l.seat_state&&['acting','ptdo','vacant'].includes(l.seat_state)&&l.name?' ('+l.seat_state+')':''}${l.status!='VERIFIED'?' <b class="u">[UNVERIFIED]</b>':''}</div>`});
const k=kids[id]||[];if(k.length)h+='<ul>'+k.map(node).join('')+'</ul>';return h+'</li>'}
document.getElementById('t').innerHTML='<ul>'+(kids['']||[]).map(node).join('')+'</ul>';
const tb=(rows,cols)=>'<table><tr>'+cols.map(c=>'<th>'+c+'</th>').join('')+'</tr>'+rows.map(r=>`<tr data-k="${esc(cols.map(c=>r[c]).join(' ').toLowerCase())}">`+cols.map(c=>'<td>'+(c.endsWith('url')?`<a href="${esc(r[c])}">link</a>`:esc(r[c]))+'</td>').join('')+'</tr>').join('')+'</table>';
document.getElementById('i').innerHTML=tb(D.installations,['id','name','reporting_component','state','site_count','status','source_url']);
document.getElementById('h').innerHTML=tb(D.headcounts,['id','org_id','measure','value','as_of','status','source_url']);
function show(x){['t','i','h'].forEach(y=>document.getElementById(y).classList.toggle('hide',y!=x))}
function f(){const q=document.getElementById('q').value.toLowerCase();document.querySelectorAll('[data-k]').forEach(e=>{e.style.display=!q||e.dataset.k.includes(q)||e.querySelector&&[...e.querySelectorAll('[data-k]')].some(c=>c.dataset.k.includes(q))?'':'none'})}
</script></body></html>"""
open(J('viewer.html'),'w').write(V.replace('__DATA__',json.dumps(data)))
print(len(lines),"tree lines;", len(rows),"legal rows;", sum('not found' in r for r in rows),"legal missing")
