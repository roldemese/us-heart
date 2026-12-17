#!/usr/bin/env python3
"""Build the U.S. military map (DRAFT) for the American heart. Public official sources only.
Inputs: tools/core_records.py (hand-entered, sourced), raw/agents/*.json (Firecrawl research-agent
reads of official pages, each item carrying the official URL it was read from), raw/mirta_points.json
(DoD MIRTA public dataset), raw/dmdc/* (DMDC strength reports), raw/plaw119_60.htm (FY2026 NDAA).
"""
import csv, json, os, re, sys, collections
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from core_records import R, CHECKED, add, usc
RAW = os.path.join(ROOT, 'raw')
def J(n):
    p = os.path.join(RAW, 'agents', n + '.json')
    return json.load(open(p))['data']['items'] if os.path.exists(p) else []
def slug(s): return re.sub(r'[^A-Z0-9]+', '-', s.upper()).strip('-')
IDS = {r['id'] for r in R}
def addx(i, p, n, ech, svc, typ, legal, src, method, notes="", status=None, component_of="", hq=""):
    if i in IDS: return i
    add(i, p, n, ech, svc, typ, legal, src or "", method, notes)
    r = R[-1]; r['component_of'] = component_of; r['hq'] = hq
    if status: r['status'] = status
    if not src: r['status'] = 'UNVERIFIED'
    IDS.add(i); return i
for r in R: r.setdefault('component_of', ''); r.setdefault('hq', '')
def setcol(i, **kw):
    for r in R:
        if r['id'] == i: r.update(kw)

# Army HQ locations from notes into hq column; ASCC alignment (army.mil/organization text)
for r in R:
    m = re.match(r'HQ: (.*)\.$', r['notes'])
    if m: r['hq'] = m.group(1); r['notes'] = ''
align = {"MIL-USA-ARCYBER":"MIL-COCOM-CYBERCOM","MIL-USA-ARTRANS":"MIL-COCOM-TRANSCOM","MIL-USA-USARCENT":"MIL-COCOM-CENTCOM",
 "MIL-USA-USAREUR-AF":"MIL-COCOM-EUCOM; MIL-COCOM-AFRICOM","MIL-USA-USARPAC":"MIL-COCOM-PACOM","MIL-USA-USASMDC":"MIL-COCOM-SPACECOM; MIL-COCOM-STRATCOM",
 "MIL-USA-USASOC":"MIL-COCOM-SOCOM","MIL-USA-USAWHC":"MIL-COCOM-NORTHCOM; MIL-COCOM-SOUTHCOM"}
for k,v in align.items(): setcol(k, component_of=v)

# ---------------- Space Force (priority section)
USSF_PARENT = {"U.S. Space Force":"MIL-USSF","United States Space Force":"MIL-USSF"}
sf = J('ussf')
sf_ids = {}
fc_map = {"CFC":"MIL-USSF-CFC","SSC":"MIL-USSF-SSC","STARCOM":"MIL-USSF-STARCOM"}
comp_cocom = {"S4S":"MIL-COCOM-SPACECOM","SPACEFOR-CENTRAL":"MIL-COCOM-CENTCOM","SPACEFOR-PACIFIC":"MIL-COCOM-PACOM",
  "SPACEFOREUR-AF":"MIL-COCOM-EUCOM; MIL-COCOM-AFRICOM","SPACEFOR-NORTH":"MIL-COCOM-NORTHCOM","USSPACEFOR-SOUTH":"MIL-COCOM-SOUTHCOM",
  "SPACEFOR-KOR":"MIL-COCOM-PACOM (via SPACEFOR-PACIFIC; supports U.S. Forces Korea)","USSPACEFOR-JPN":"MIL-COCOM-PACOM (via SPACEFOR-PACIFIC; supports U.S. Forces Japan)"}
sf_leaders = []
for it in sf:
    cat = it.get('category',''); ab = (it.get('abbreviation') or '').replace(' ', ''); nm = it['name']
    src = it.get('source_url'); ok = it.get('verified') and src
    if cat == 'USSF field command':
        i = fc_map[ab]; addx(i, "MIL-USSF", f"{nm} ({ab})" if 'Space Force' in nm or ab!='CFC' else f"U.S. Space Force {nm} ({ab})", "field command (FLDCOM)", "space force", "command",
             "10 U.S.C. 9081; 9013 (SecAF organizing authority)", src, "agent-read", hq=it.get('headquarters',''))
        if ab=='CFC': setcol(i, notes="Formerly Space Operations Command (SpOC); spaceforce.mil biography list also shows 'U.S. Space Force Combat Forces Command'.")
        sf_leaders.append((i, it))
    elif cat == 'USSF service component field command':
        par = "MIL-USSF-SPACEFOR-PACIFIC" if ab in ("SPACEFOR-KOR","USSPACEFOR-JPN") else "MIL-USSF"
        i = addx(f"MIL-USSF-{slug(ab)}", par, f"{nm} ({ab})", "service component field command", "space force", "service_component",
             "10 U.S.C. 9081; 10 U.S.C. 162 (forces assigned to combatant commands)", src, "agent-read", component_of=comp_cocom.get(ab,''), hq=it.get('headquarters',''))
        sf_leaders.append((i, it))
    elif cat.startswith('Mission/space/base') or cat == 'STARCOM delta':
        p = it.get('parent','')
        par = "MIL-USSF-CFC" if 'Combat Forces' in p else "MIL-USSF-SSC" if 'Space Systems' in p else "MIL-USSF-STARCOM" if 'STARCOM' in p or 'Training' in p else "MIL-USSF"
        typ = ("mission delta" if nm.startswith('Mission Delta') else "space base delta" if nm.startswith('Space Base Delta') else
               "space launch delta" if nm.startswith('Space Launch Delta') else "system delta" if nm.startswith('System Delta') else "space delta")
        weak = '/Newsroom/' in (src or '') or 'infographic' in (src or '')
        i = addx(f"MIL-USSF-{slug(ab)}", par, nm, "delta", "space force", typ, "10 U.S.C. 9081", src, "agent-read",
             notes=(it.get('note') or '')[:300] + (" Source is a news article or infographic page, not a unit page; recheck in round 2." if weak else ""),
             hq=it.get('headquarters',''))
    elif cat == 'Direct reporting unit':
        legal = "10 U.S.C. 9087" if ab=='SDA' else "10 U.S.C. 9081"
        addx(f"MIL-USSF-{slug(ab)}", "MIL-USSF", f"{nm} ({ab})", "direct reporting unit", "space force", "dru", legal, src, "agent-read", hq=it.get('headquarters',''),
             notes=(it.get('note') or '')[:200])
    elif cat in ('USSF senior leader','USSF deputy chief'):
        sf_leaders.append(("MIL-USSF", it))
# Space Staff node + S4S deltas from the S4S page are not itemized by the agent; add Space Staff as HQ node
addx("MIL-USSF-SPACESTAFF","MIL-USSF","Office of the Chief of Space Operations (Space Staff)","service headquarters","space force","headquarters","10 U.S.C. 9084-9085",
     "https://www.spaceforce.mil/About-Us/Leadership/","direct-read", notes="HQ at the Pentagon (spaceforce.mil). Deputy chiefs (S1, S2, S3, S5/8/9, S6) are positions in leaders.csv.")
# Space Force element to NRO: deliberately position-only
addx("MIL-USSF-SFELM-NRO","MIL-USSF","Space Force Element to the National Reconnaissance Office (subordinate deltas not mapped)","service element","space force","element","10 U.S.C. 9081","",
     "discovery-only", notes="Subordinate deltas appear only on non-official pages (Wikipedia, several marked 'citation needed'). Left out on the OPSEC line; Martin to rule.", status="UNVERIFIED")
# S4S operational deltas named on non-official discovery list only
for n,code in [("Space Delta 5 - Combined Space Operations Center (named by Wikipedia; not confirmed on an official page this round)","DEL5"),
               ("Space Delta 15 - National Space Defense Center (named by Wikipedia; not confirmed on an official page this round)","DEL15")]:
    addx(f"MIL-USSF-{code}","MIL-USSF-S4S",n,"delta","space force","space delta","10 U.S.C. 9081","","discovery-only",status="UNVERIFIED",
         notes="Discovery source: en.wikipedia.org/wiki/Structure_of_the_United_States_Space_Force (not official). Confirm on spaceforces-space.mil in round 2.")

# ---------------- Echelons (Army / Navy / USMC / USAF)
ech = J('echelons')
NAMEMAP = {}
def reg(name, i): NAMEMAP[name.lower()] = i
for r in R: reg(r['name'], r['id'])
army_parent = {"U.S. Army":"MIL-USA","III Armored Corps":"MIL-USA-III-CORPS","I Corps":"MIL-USA-I-CORPS","XVIII Airborne Corps":"MIL-USA-XVIII-ABN-CORPS"}
corps_ids = {"I Corps":"MIL-USA-I-CORPS","III Armored Corps":"MIL-USA-III-CORPS","V Corps":"MIL-USA-V-CORPS","XVIII Airborne Corps":"MIL-USA-XVIII-ABN-CORPS"}
# Direct-read checks of corps pages (2026-12-07): which divisions each corps page lists
DIRECT_DIV = {"III Armored Corps":{"1st Cavalry Division","1st Armored Division","1st Infantry Division"},
              "XVIII Airborne Corps":{"3rd Infantry Division","10th Mountain Division","82nd Airborne Division","101st Airborne Division (Air Assault)"}}
CORPS_SRC = {"III Armored Corps":"https://home.army.mil/hood/units-tenants/iii-corps","XVIII Airborne Corps":"https://home.army.mil/bragg/units-tenants/xviii-airborne-co"}
for it in ech:
    s = it['service']; e = it['echelon']; nm = it['name']; src = it.get('source_url'); hq = it.get('headquarters','')
    if s == 'U.S. Army':
        if e == 'corps':
            i = corps_ids[nm]; addx(i, "MIL-USA", nm, "corps", "army", "corps", "10 U.S.C. 7013", src, "direct-read" if nm in CORPS_SRC else "agent-read", hq=hq)
            if nm in CORPS_SRC: setcol(i, source_url=CORPS_SRC[nm])
        elif e == 'numbered army':
            addx(f"MIL-USA-{slug(nm.split(' (')[0])}", "MIL-USA", nm, "numbered army", "army", "army", "10 U.S.C. 7013", src, "agent-read", hq=hq,
                 notes="Source is a 2018 army.mil news article; recheck." if 'article/204070' in (src or '') else "")
        elif e == 'division':
            par = it.get('parent','')
            for cp, divs in DIRECT_DIV.items():
                if nm.split(' (')[0] in divs or nm in divs:
                    if cp != par: it['note'] = f"Research agent said {par}; the {cp} page (read 2026-12-07) lists it, so filed under {cp}. Counted as an agent error in the red-team pass."
                    par = cp
            direct = nm.split(' (')[0] in DIRECT_DIV.get(par, set()) or nm in DIRECT_DIV.get(par, set())
            st = None if direct else ("UNVERIFIED" if (src and par in CORPS_SRC and not direct) else None)
            note = ""
            if direct: src2 = CORPS_SRC[par]; method="direct-read"; note = it.get('note','') if 'agent error' in it.get('note','') else ""
            else:
                src2 = src; method="agent-read"
                if par in CORPS_SRC: note = f"Agent placed this under {par}, but that corps page (read 2026-12-07) does not list it. Parent corps UNVERIFIED."; st="UNVERIFIED"
                else: note = f"Parent corps ({par}) reported by research agent; I Corps page read 2026-12-07 did not itemize divisions in the captured text."
            addx(f"MIL-USA-{slug(nm.split(' (')[0])}", army_parent.get(par,"MIL-USA") if (direct or par not in CORPS_SRC) else "MIL-USA", nm, "division", "army", "division",
                 "10 U.S.C. 7013", src2, method, notes=note, status=st, hq=hq)
    elif s == 'U.S. Navy':
        i = f"MIL-USN-{slug(nm.split(' (')[0])}"
        p = it.get('parent','')
        par = {"Chief of Naval Operations":"MIL-USN","U.S. Navy":"MIL-USN","Department of the Navy":"MIL-USN","U.S. Fleet Forces Command":"MIL-USN-U-S-FLEET-FORCES-COMMAND",
               "U.S. Pacific Fleet":"MIL-USN-U-S-PACIFIC-FLEET","U.S. Fleet Cyber Command":"MIL-USN-U-S-FLEET-CYBER-COMMAND",
               "U.S. Naval Forces Europe-Africa":"MIL-USN-U-S-NAVAL-FORCES-EUROPE-AFRICA","U.S. Naval Forces Central Command":"MIL-USN-NAVCENT"}.get(p, "MIL-USN")
        addx(i, par, nm, e, "navy", e.replace(' ','_'), "10 U.S.C. 8013, 8062", src, "agent-read", hq=hq,
             notes=("Parent reported as '"+p+"'." if par=="MIL-USN" and p not in ("Chief of Naval Operations","U.S. Navy","Department of the Navy") else ""))
    elif s == 'U.S. Marine Corps':
        i = f"MIL-USMC-{slug(nm.split(' (')[0])}"
        p = it.get('parent','')
        par = {"Headquarters Marine Corps":"MIL-USMC","MARFORPAC":"MIL-USMC-U-S-MARINE-CORPS-FORCES-PACIFIC","MARFORCOM":"MIL-USMC-MARINE-FORCES-COMMAND",
               "Marine Forces Reserve":"MIL-USMC-MARINE-FORCES-RESERVE","I Marine Expeditionary Force":"MIL-USMC-I-MARINE-EXPEDITIONARY-FORCE",
               "II Marine Expeditionary Force":"MIL-USMC-II-MARINE-EXPEDITIONARY-FORCE","III Marine Expeditionary Force":"MIL-USMC-III-MARINE-EXPEDITIONARY-FORCE"}.get(p,"MIL-USMC")
        legal = "10 U.S.C. 10173" if 'Reserve' in nm and 'Forces' in nm else "10 U.S.C. 8063"
        addx(i, par, nm, e, "marine corps", e.replace(' ','_'), legal, src, "agent-read", hq=hq)
    elif s == 'U.S. Air Force':
        i = f"MIL-USAF-{slug(nm.split(' (')[0])}"
        p = it.get('parent','')
        par = "MIL-USAF" if p.startswith('Headquarters') else f"MIL-USAF-{slug(p)}"
        legal = "10 U.S.C. 10174" if nm=='Air Force Reserve Command' else "10 U.S.C. 9013, 9062"
        addx(i, par, nm, e, "air force", e.replace(' ','_'), legal, src, "agent-read", hq=hq,
             notes=("Source page is the parent MAJCOM or unit index, not this unit's own page." if (src and ('/Units/' in src and slug(nm)[:4] not in slug(src)) ) else ""))
# Navy NAVCENT is referenced as parent of 5th Fleet; add if missing
if not any(r['id']=="MIL-USN-NAVCENT" for r in R):
    addx("MIL-USN-NAVCENT","MIL-USN","U.S. Naval Forces Central Command (NAVCENT)","fleet command","navy","fleet_command","10 U.S.C. 8013",
         "https://www.cusnc.navy.mil/Subs-and-Squadrons/","agent-read", component_of="MIL-COCOM-CENTCOM",
         notes="Named as the parent of U.S. Fifth Fleet on the cusnc.navy.mil page cited by the agent.")
for k,v in {"MIL-USN-U-S-FLEET-FORCES-COMMAND":"MIL-COCOM-NORTHCOM","MIL-USN-U-S-PACIFIC-FLEET":"MIL-COCOM-PACOM",
            "MIL-USN-U-S-NAVAL-FORCES-EUROPE-AFRICA":"MIL-COCOM-EUCOM; MIL-COCOM-AFRICOM","MIL-USN-U-S-FLEET-CYBER-COMMAND":"MIL-COCOM-CYBERCOM"}.items():
    setcol(k, component_of=v + " (UNVERIFIED alignment; confirm on COCOM component pages)")

# ---------------- Coast Guard, reserves, National Guard
for it in J('cg_reserve_ng'):
    g = it['group']; nm = it['name']; src = it.get('source_url'); hq = it.get('headquarters','')
    if g == 'Area command':
        addx(f"MIL-USCG-{slug(nm.replace('U.S. Coast Guard ',''))}", "MIL-USCG", nm, "area", "coast guard", "area", "14 U.S.C. 504", src, "agent-read", hq=hq)
    elif g == 'District':
        area = "MIL-USCG-PACIFIC-AREA" if 'pacificarea' in (src or '') else "MIL-USCG-ATLANTIC-AREA"
        addx(f"MIL-USCG-{slug(nm.replace('U.S. Coast Guard ',''))}", area, nm, "district", "coast guard", "district", "14 U.S.C. 504", src, "agent-read", hq=hq,
             notes="District names changed in 2025 (e.g., First District -> Northeast District) per uscg.mil area pages.")
    elif g == 'Mission support command':
        addx(f"MIL-USCG-{slug(nm.split(' (')[0])}", "MIL-USCG", nm, "headquarters command", "coast guard", "command", "14 U.S.C. 504", src, "agent-read", hq=hq)
    elif g.startswith('Army Reserve'):
        if nm == 'U.S. Army Reserve Command':
            addx("MIL-USAR-USARC","MIL-USA","U.S. Army Reserve Command (USARC)","reserve command","army","reserve_command","10 U.S.C. 10171",src,"agent-read")
        else:
            addx(f"MIL-USAR-{slug(nm)}","MIL-USAR-USARC",nm,"reserve " + ("readiness division" if 'Readiness' in nm else "major command"),"army","reserve_command","10 U.S.C. 10171",src,"agent-read",hq=hq)
    elif g.startswith('Air Force Reserve Command'):
        pass  # covered by echelons (4th/10th/22nd AF)
    elif g == 'Navy Reserve':
        addx("MIL-USNR-NAVRESFOR","MIL-USN","Navy Reserve Force (Commander, Navy Reserve Force)","reserve command","navy","reserve_command","10 U.S.C. 10172",src,"agent-read",hq=hq)
    elif g == 'Joint Force Headquarters':
        st = nm.replace(' National Guard Joint Force Headquarters','')
        note = (it.get('note') or '')
        m = re.search(r'website: (\S+)', note)
        addx(f"MIL-NG-JFHQ-{slug(st)}","MIL-NGB",f"Joint Force Headquarters - {st} National Guard","state joint force headquarters","guard","jfhq",
             "32 U.S.C. 104, 314 (adjutant general); 10 U.S.C. 10503",src,"agent-read",
             notes=("State Guard site listed by NGB: " + m.group(1).rstrip('.')) if m else "")
    elif g == 'Directorate':
        addx(f"MIL-NGB-{slug(nm)}","MIL-NGB",f"{nm} (NGB directorate)","NGB directorate","guard","directorate","10 U.S.C. 10506",src,"agent-read")
# Reserve components (statute) as nodes
for i,p,n,svc,l in [("MIL-RC-ARNGUS","MIL-USA","Army National Guard of the United States (reserve component)","army","10 U.S.C. 10101, 10105"),
    ("MIL-RC-USAR","MIL-USA","Army Reserve (reserve component)","army","10 U.S.C. 10101, 10104"),
    ("MIL-RC-USNR","MIL-USN","Navy Reserve (reserve component)","navy","10 U.S.C. 10101, 10108"),
    ("MIL-RC-USMCR","MIL-USMC","Marine Corps Reserve (reserve component)","marine corps","10 U.S.C. 10101, 10109"),
    ("MIL-RC-ANGUS","MIL-USAF","Air National Guard of the United States (reserve component)","air force","10 U.S.C. 10101, 10111"),
    ("MIL-RC-USAFR","MIL-USAF","Air Force Reserve (reserve component)","air force","10 U.S.C. 10101, 10110"),
    ("MIL-RC-USCGR","MIL-USCG","Coast Guard Reserve (reserve component)","coast guard","10 U.S.C. 10101(7)")]:
    addx(i,p,n,"reserve component",svc,"reserve_component",l,usc(10,"10101"),"statute",notes="Space Force has no reserve component listed in 10 U.S.C. 10101 (text read on the box).")

# Generic echelon definitions (positions only, no unit lists) for levels below what official pages itemize
GEN = [("MIL-GEN-ARMY-BDE","MIL-USA","Army brigade / brigade combat team (generic echelon; units not itemized this round)","army"),
       ("MIL-GEN-ARMY-BN","MIL-GEN-ARMY-BDE","Army battalion (generic echelon)","army"),
       ("MIL-GEN-NAVY-CSG","MIL-USN","Carrier strike group / expeditionary strike group (generic echelon; assignments not mapped on OPSEC line)","navy"),
       ("MIL-GEN-USAF-WING","MIL-USAF","Air Force wing -> group -> squadron (generic echelon; wings not itemized this round)","air force"),
       ("MIL-GEN-USSF-SQ","MIL-USSF","Space Force squadron (generic echelon under deltas; squadrons not itemized this round)","space force"),
       ("MIL-GEN-USMC-REG","MIL-USMC","Marine regiment / group -> battalion / squadron (generic echelon)","marine corps"),
       ("MIL-GEN-USCG-SECTOR","MIL-USCG","Coast Guard sector / air station / cutter (generic echelon; not itemized)","coast guard")]
for i,p,n,s in GEN:
    addx(i,p,n,"generic echelon",s,"generic","", "", "discovery-only", status="UNVERIFIED",
         notes="Definition only. Brief allows generic echelons where unit lists are not public or not yet pulled.")

# ---------------- COCOM leaders + components (tools/cocom_records.py)
from cocom_records import LEADERS as COC_L, COMP as COC_C, HQ as COC_HQ
for k,v in COC_HQ.items(): setcol("MIL-COCOM-"+k, hq=v)
setcol("MIL-COCOM-PACOM", notes="pacom.mil Leadership page itself titles the commander 'Commander, U.S. Pacific Command' (read 2026-12-07); the statutory/UCP basis of the rename is UNVERIFIED.")
PARENT_SVC={"army":"MIL-USA","navy":"MIL-USN","marine corps":"MIL-USMC","air force":"MIL-USAF","space force":"MIL-USSF"}
for cocs, ex, nid, nm, kind, svc, src, method, hq, note in COC_C:
    cids="; ".join("MIL-COCOM-"+c.strip() for c in cocs.split(";"))
    if ex:
        r=next(x for x in R if x['id']==ex)
        for c in cids.split("; "):
            if c not in r['component_of']: r['component_of']=(r['component_of']+"; " if r['component_of'] else "")+c+(" (agent-read)" if method=="agent-read" else "")
        r['component_of']=re.sub(r" \(UNVERIFIED alignment; confirm on COCOM component pages\)","",r['component_of'])
        if note: r['notes']=(r['notes']+" "+note).strip()
        if hq and not r['hq']: r['hq']=hq
        continue
    if kind=="service_component":
        par=PARENT_SVC[svc]; 
        if nid=="MIL-USA-SETAF-AF": par="MIL-USA-USAREUR-AF"
        addx(nid,par,nm,"COCOM service component",svc,"service_component","10 U.S.C. 162",src,method,notes=note,component_of=cids,hq=hq)
    elif kind=="binational_command":
        addx(nid,"MIL-COCOM-NORTHCOM",nm,"binational command","joint","binational_command","NORAD Agreement (treaty-level executive agreement; text not cross-referenced this round)",src,method,notes=note,status="VERIFIED")
    else:
        ech={"jtf":"joint task force","subunified_command":"subordinate unified command","subordinate_command":"subordinate command","partner_listed":"listed partner"}[kind]
        addx(nid,cids.split("; ")[0],nm,ech,"joint",kind,"10 U.S.C. 161, 164" if kind!="subunified_command" else "10 U.S.C. 161, 164 (sub-unified per UCP)",src,method,notes=note,hq=hq,
             status="UNVERIFIED" if "UNVERIFIED" in note else None)
# Third Army duplicate of USARCENT; Fifth Army vs USAWHC
R[:]=[r for r in R if r['id']!="MIL-USA-THIRD-ARMY"]; IDS.discard("MIL-USA-THIRD-ARMY")
setcol("MIL-USA-USARCENT", notes="Also styled Third Army.")
setcol("MIL-USA-FIFTH-ARMY", status="UNVERIFIED", notes="Only source is a 2018 army.mil article. NORTHCOM (2026-12-07) lists U.S. Army Western Hemisphere Command as its Army component, so U.S. Army North may have been folded into USAWHC. Round 2.")
# ---------------- validate & write orgs.csv
ids = [r['id'] for r in R]; dup = [k for k,v in collections.Counter(ids).items() if v>1]
assert not dup, dup
idset = set(ids)
for r in R:
    if r['parent_id'] and r['parent_id'] not in idset:
        r['notes'] = (r['notes'] + f" Parent {r['parent_id']} not in map; attached to service root.").strip()
        r['parent_id'] = {"army":"MIL-USA","navy":"MIL-USN","marine corps":"MIL-USMC","air force":"MIL-USAF","space force":"MIL-USSF","coast guard":"MIL-USCG"}.get(r['service'],"MIL-DOW")
    if not r['source_url']: r['status'] = 'UNVERIFIED'
# ---------------- red-team follow-ups (tools/redteam.py)
for r in R:
    r['parent_check'] = 'yes' if r['verify_method'] in ('direct-read','statute') else ('n/a' if not r['parent_id'] else 'unchecked')
RT = {"MIL-USSF-S4S":("HQ not stated on the S4S page read in red-team pass; HQ UNVERIFIED.","yes"),
      "MIL-USSF-MD2":("Red-team: parent CFC implied only by the CFC site hosting the fact sheet.","implied"),
      "MIL-USN-U-S-SEVENTH-FLEET":("Red-team: parent PACFLT not stated on c7f.navy.mil page read; parent UNVERIFIED.","no"),
      "MIL-USMC-I-MARINE-EXPEDITIONARY-FORCE":("Red-team: cited contact page does not state HQ or parent; both UNVERIFIED.","no"),
      "MIL-USA-4TH-INFANTRY-DIVISION":("", "no"),
      "MIL-USSF-SLD30":("Red-team OK.","yes"),"MIL-USSF-DEL1":("Red-team OK.","yes"),"MIL-USCG-NORTHEAST-DISTRICT":("Red-team OK.","yes"),
      "MIL-USAF-FIFTEENTH-AIR-FORCE":("Red-team OK.","yes"),"MIL-USMC-3RD-MARINE-AIRCRAFT-WING":("Red-team OK.","yes")}
for k,(n,pc) in RT.items():
    for r in R:
        if r['id']==k:
            if n: r['notes']=(r['notes']+" "+n).strip()
            r['parent_check']=pc
OCOLS = ["id","parent_id","name","echelon","service","type","legal_basis","source_url","checked_date","status","verify_method","parent_check","hq","component_of","people_map_org_id","notes"]
with open(os.path.join(ROOT,'orgs.csv'),'w',newline='') as f:
    w = csv.DictWriter(f, OCOLS, extrasaction='ignore'); w.writeheader(); [w.writerow(r) for r in R]

# ---------------- leaders.csv
L = []
def lead(org, title, name, rank, src, method, status="VERIFIED", acting=False, pm="", note=""):
    L.append(dict(id=f"MIL-L-{len(L)+1:03d}", org_id=org, title=title, name=name, rank=rank, acting="yes" if acting else "",
                  source_url=src or "", checked_date=CHECKED, status=status if src else "UNVERIFIED", verify_method=method, people_map_position_id=pm, notes=note))
WAR_LEAD = "https://www.war.gov/About/Leadership/"
lead("MIL-OSW","Secretary of War (statutory: Secretary of Defense)","Pete Hegseth","HON",WAR_LEAD,"direct-read",pm="P08738")
lead("MIL-OSW","Deputy Secretary of War (statutory: Deputy Secretary of Defense)","Steve Feinberg","HON",WAR_LEAD,"direct-read",pm="P08728")
NAME_OK = re.compile(r'^(Gen\.?|General|Adm\.?|Admiral|Lt\.? Gen\.?|Lieutenant General|Vice Adm\.?|Vice Admiral|LIEUTENANT GENERAL|GENERAL)$', re.I)
SEA_TITLES = re.compile(r'Sergeant Major of the|Master Chief Petty Officer of the|Chief Master Sg?t?\.? of the|Senior Enlisted Advisor|Senior Enlisted Leader|Chief Master Sergeant of the', re.I)
def can_name(rank, title, civilian_pas=False):
    if civilian_pas: return True
    if rank and NAME_OK.match(rank.strip()): return True
    if SEA_TITLES.search(title or ''): return True
    return False
pmap = {"Under Secretary of the Army":"P05068","Secretary of the Air Force":"P04994","Under Secretary of the Air Force":"P05001",
        "Acting Secretary of the Navy":"P05416","Acting Secretary of the Army":"P05066","Chairman, Joint Chiefs of Staff":"J-IND-CJCS",
        "Vice Chairman, Joint Chiefs of Staff":"J-IND-VCJCS","Chief of Naval Operations":"J-IND-CNO","Commandant of the Marine Corps":"J-IND-CMC",
        "Chief of Staff of the Air Force":"J-IND-CSAF","Chief of Space Operations":"J-IND-CSO","Chief, National Guard Bureau":"J-IND-CNGB","Chief of Staff of the Army":"J-IND-CSA"}
orgmap = {"U.S. Army":"MIL-DA","U.S. Navy":"MIL-DN","U.S. Marine Corps":"MIL-USMC","U.S. Air Force":"MIL-DAF","U.S. Space Force":"MIL-USSF",
          "U.S. Coast Guard":"MIL-USCG","National Guard Bureau":"MIL-NGB","Joint Chiefs of Staff":"MIL-JCS","Joint Staff":"MIL-JS"}
seen = set()
for it in J('leaders'):
    org = it['organization']; t = it['title']; nm = it.get('name') or ''; rk = it.get('rank') or ''
    if org == 'U.S. Space Force' and 'Secretary' in t: continue  # duplicate of DAF rows
    oid = orgmap.get(org) or ("MIL-JS-J" + re.sub(r"\D","",org.split("J")[-1]) if org.startswith('Joint Staff J') else "MIL-JS")
    civ = ('Secretary' in t)
    key = (oid, t.lower())
    if key in seen: continue
    seen.add(key)
    note = (it.get('note') or '')[:220]
    pm = pmap.get(t, "")
    if not it.get('verified') or not nm:
        lead(oid, t, "", "", None, "agent-read", note=("Position shown as vacant on the official page. " if 'vacant' in note.lower() else "") + note, pm=pm); continue
    if can_name(rk, t, civ):
        lead(oid, t, nm, rk, it['source_url'], "agent-read", acting=bool(it.get('acting')), pm=pm, note=note)
    else:
        lead(oid, t, "", rk + " (position only; below 3-star naming line)", it['source_url'], "agent-read", note="Name withheld by the people rule (below 3-star).")
for oid, it in sf_leaders:
    t = it.get('leader_title') or it.get('name'); nm = it.get('leader_name_rank') or ''
    if oid == "MIL-USSF" and it.get('category') == 'USSF senior leader': continue  # already from leaders agent
    title = t if oid=="MIL-USSF" else f"{t}, {next(r for r in R if r['id']==oid)['name']}"
    m = re.match(r'^((?:Lt\.|Maj\.|Brig\.|Col\.|Gen\.|Chief Master Sgt\.)\s?(?:Gen\.)?)\s*(.*)$', nm)
    rk, person = (m.group(1).strip(), m.group(2)) if m else ("", nm)
    if not nm or not it.get('verified'):
        lead(oid, title, "", "", None, "agent-read", note=(it.get('note') or '')[:220]); continue
    if rk in ("Lt. Gen.","Gen."):
        lead(oid, title, person, rk, it['source_url'], "agent-read")
    else:
        lead(oid, title, "", (rk or "SES/civilian") + " (position only; below naming line)", it['source_url'], "agent-read", note="Name withheld by the people rule.")
for c,t,nm,rk,src,method in COC_L:
    cid="MIL-COCOM-"+c; cname=next(r for r in R if r['id']==cid)['name'].split(' (')[0]
    if not can_name(rk, t) and not re.search(r'Enlisted|Senior Enlisted', t): lead(cid, f"{t}, {cname}", "", rk+" (position only)", src, method); continue
    lead(cid, f"{t}, {cname}", nm, rk, src, method)
# OSW PAS officials: point to the people map rather than duplicate names
for oid, pid, t in [("MIL-OSW-USW-RE","P08885","Under Secretary of War for Research and Engineering"),("MIL-OSW-USW-AS","P08774","Under Secretary of War for Acquisition and Sustainment"),
    ("MIL-OSW-USW-C","P08803","Under Secretary of War (Comptroller)"),("MIL-OSW-USW-PR","P08822","Under Secretary of War for Personnel and Readiness"),
    ("MIL-OSW-USW-IS","P08809","Under Secretary of War for Intelligence and Security"),("MIL-OSW-USW-P","P08847","Under Secretary of War for Policy"),
    ("MIL-OSW-GC","P08707","General Counsel"),("MIL-OSW-CAPE","P08679","Director, CAPE"),("MIL-OSW-IG","P01172","Inspector General"),
    ("MIL-OSW-DOTE","P08695","Director, Operational Test and Evaluation"),("MIL-OSW-CIO","P08644","Chief Information Officer"),("MIL-AG-NRO","P08731","Director, NRO")]:
    lead(oid, t, "(named in us_people_map holders.csv; not duplicated here)", "", "https://www.opm.gov/about-us/open-government/plum-reporting/plum-data/", "people-map-link", pm=pid,
         note="Civilian PAS office. Holder is maintained in us_people_map (PLUM + Jimmy verification).")
LCOLS = ["id","org_id","title","name","rank","acting","source_url","checked_date","status","verify_method","people_map_position_id","notes"]
with open(os.path.join(ROOT,'leaders.csv'),'w',newline='') as f:
    w = csv.DictWriter(f, LCOLS); w.writeheader(); [w.writerow(x) for x in L]

# ---------------- installations.csv (MIRTA public points layer)
MIRTA_SRC = "https://www.acq.osd.mil/eie/imr/rpid/disdi/index.html"
MIRTA_API = "https://services7.arcgis.com/n1YM8pTrFmm7L4hs/arcgis/rest/services/mirta/FeatureServer/0"
comp = {"usa":"army","usar":"army reserve","armyNationalGuard":"army national guard","usn":"navy","usnr":"navy reserve","usmc":"marine corps",
        "usmcr":"marine corps reserve","usaf":"air force (includes Space Force bases)","afr":"air force reserve","airNationalGuard":"air national guard","whs":"WHS (OSD)","other":"other"}
pts = [f['attributes'] for f in json.load(open(os.path.join(RAW,'mirta_points.json')))['features']]
I = []
for a in sorted(pts, key=lambda a:(a['STATENAMECODE'].upper(), a['SITEREPORTINGCOMPONENT'], a['SITENAME'])):
    if a['SITEOPERATIONALSTATUS'].lower() != 'act': continue
    nm = a['SITENAME'].strip()
    svc = comp.get(a['SITEREPORTINGCOMPONENT'], a['SITEREPORTINGCOMPONENT'])
    if re.search(r'Space Force Base|\bSFB\b|Space Force Station|\bSFS\b', nm): svc = 'space force (reported under usaf)'
    I.append(dict(id=f"MIL-I-{len(I)+1:04d}", name=nm, feature_name=a['FEATURENAME'].strip(), reporting_component=svc, state=a['STATENAMECODE'].upper(),
                  country=a['COUNTRYNAME'].upper(), joint_base="yes" if a['ISJOINTBASE']=='yes' else "", source_url=MIRTA_SRC, dataset_url=MIRTA_API,
                  checked_date=CHECKED, status="VERIFIED", notes="Public MIRTA point (no coordinates kept). Operational status 'act'. Dataset vintage: ArcGIS item last modified about Sept. 2025 (USACE CRREL); names may lag 2025-26 renamings."))
ICOLS = ["id","name","feature_name","reporting_component","state","country","joint_base","source_url","dataset_url","checked_date","status","notes"]
with open(os.path.join(ROOT,'installations.csv'),'w',newline='') as f:
    w = csv.DictWriter(f, ICOLS); w.writeheader(); [w.writerow(x) for x in I]

# ---------------- headcounts.csv
DM = "https://dwp.dmdc.osd.mil/dwp/app/dod-data-reports/workforce-reports"
H = []
def hc(org, measure, value, as_of, src, file_url, note=""):
    H.append(dict(id=f"MIL-H-{len(H)+1:03d}", org_id=org, measure=measure, value=value, as_of=as_of, source_url=src, file_url=file_url,
                  checked_date=CHECKED, status="VERIFIED", notes=note))
AD = "https://dwp.dmdc.osd.mil/dwp/api/downloadZ?fileId=143849&groupName=milTop"
for org,v in [("MIL-USA",457313),("MIL-USN",348922),("MIL-USMC",171822),("MIL-USAF",320727),("MIL-USSF",10834),("MIL-DOW",1309618),("MIL-USCG",43390)]:
    hc(org,"active duty military strength",v,"2026-10-31",DM,AD,"DMDC 'Active Duty Military Strength by Service' for Oct. 31, 2026." + (" Total DoD (excludes Coast Guard)." if org=="MIL-DOW" else ""))
hc("","active duty military strength, all services incl. Coast Guard",1353008,"2026-10-31",DM,AD,"DMDC total active duty strength.")
SR = "https://dwp.dmdc.osd.mil/dwp/api/downloadZ?fileId=143846&groupName=resRankGrade"
for org,v in [("MIL-RC-ARNGUS",328280),("MIL-RC-USAR",170219),("MIL-RC-USNR",58147),("MIL-RC-USMCR",33767),("MIL-RC-ANGUS",106500),("MIL-RC-USAFR",64325),("MIL-RC-USCGR",6172)]:
    hc(org,"Selected Reserve strength",v,"2026-10-31",DM,SR,"DMDC 'Selected Reserves by Rank/Grade', Oct. 31, 2026 (grand total).")
hc("MIL-DOW","Selected Reserve strength, total DoD",761238,"2026-10-31",DM,SR,"Excludes Coast Guard Reserve (6,172) and PHS Reserve (36).")
CV = "https://dwp.dmdc.osd.mil/dwp/api/downloadZ?fileId=143815&groupName=milRegionCountry"
for org,v in [("MIL-DA",189370),("MIL-DN",185914),("MIL-USMC",16158),("MIL-DAF",158865),("MIL-DAG",143107),("MIL-DOW",693414)]:
    hc(org,"DoD appropriated-fund civilian personnel",v,"2026-09-30",DM,CV,"DMDC 'Military and DoD APF Civilian Personnel by Assigned Duty Location', Sept. 30, 2026." +
       (" DMDC column '4TH ESTATE (DOD)' = OSD, defense agencies, field activities, Joint Staff etc.; attached to the Defense Agencies group as nearest node." if org=="MIL-DAG" else "") +
       (" Navy column; Marine Corps civilians are a separate DMDC column." if org=="MIL-DN" else ""))
hc("MIL-DOW","DoD civilian headcount (OPM published records)",668724,"2026-09-30","https://data.opm.gov/get-data/data-downloads","",
   "Carried from us_people_map orgs.csv (OPM EHRI status, Sept. 2026). Differs from DMDC APF count; different scope and method.")
ND = "https://www.govinfo.gov/content/pkg/PLAW-119publ60/html/PLAW-119publ60.htm"
for org,v in [("MIL-USA",454000),("MIL-USN",344600),("MIL-USMC",172300),("MIL-USAF",321500),("MIL-USSF",10400)]:
    hc(org,"authorized active-duty end strength (FY2026 NDAA sec. 401)",v,"2026-09-30",ND,ND,"Pub. L. 119-60, sec. 401. Coast Guard end strength is set in Coast Guard authorization acts, not here.")
for org,v in [("MIL-RC-ARNGUS",328000),("MIL-RC-USAR",172000),("MIL-RC-USNR",57500),("MIL-RC-USMCR",33600),("MIL-RC-ANGUS",106300),("MIL-RC-USAFR",67500),("MIL-RC-USCGR",8500)]:
    hc(org,"authorized Selected Reserve end strength (FY2026 NDAA sec. 411)",v,"2026-09-30",ND,ND,"Pub. L. 119-60, sec. 411(a).")
HCOLS = ["id","org_id","measure","value","as_of","source_url","file_url","checked_date","status","notes"]
with open(os.path.join(ROOT,'headcounts.csv'),'w',newline='') as f:
    w = csv.DictWriter(f, HCOLS); w.writeheader(); [w.writerow(x) for x in H]

stats = dict(orgs=len(R), leaders=len(L), installations=len(I), headcounts=len(H),
             orgs_unverified=sum(r['status']!='VERIFIED' for r in R), leaders_unverified=sum(x['status']!='VERIFIED' for x in L),
             leaders_named=sum(bool(x['name']) and not x['name'].startswith('(') for x in L),
             by_method=collections.Counter(r['verify_method'] for r in R), by_service=collections.Counter(r['service'] for r in R),
             cocom_records=len(COC_C))
json.dump(stats, open(os.path.join(ROOT,'build_stats.json'),'w'), indent=1, default=dict)
print(json.dumps(stats, indent=1, default=dict))
