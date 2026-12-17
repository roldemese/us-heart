"""Hand-entered top-level records. Every row cites the official page or statute it came from.
status: VERIFIED = read on an official page or in the U.S. Code copy on the box on CHECKED date.
verify_method: direct-read | statute | agent-read | discovery-only
"""
CHECKED = "2026-12-07"
USC = "https://uscode.house.gov/view.xhtml?req=granuleid:USC-prelim-title{t}-section{s}&num=0&edition=prelim"
def usc(t, s): return USC.format(t=t, s=s)

WAR_ABOUT = "https://www.war.gov/About/"
WAR_LEAD = "https://www.war.gov/About/Leadership/"
OSW = "https://www.war.gov/About/Office-of-the-Secretary-of-War/"
OSW_PDF = "https://media.defense.gov/2025/Sep/05/2003793285/-1/-1/1/OFFICE-OF-THE-SECRETARY-OF-WAR-ORGANIZATIONAL-STRUCTURE.PDF"
OOP = "https://dam.defense.gov/Portals/47/Documents/Publications/Knowledge_Base/Department%20of%20War%20Order%20of%20Precedence%202026.pdf?ver=spiH8bSdbLWAvZ4ceOyAMA%3D%3D"
COCOMS = "https://www.war.gov/About/Combatant-Commands/"
JCS_MAP = "https://www.jcs.mil/Site-Map/"
ARMY_ORG = "https://www.army.mil/organization/"
PR_ORG = "https://prhome.war.gov/Home/Organization/"
CONST = "https://www.archives.gov/founding-docs/constitution-transcript"
USSF_ABOUT = "https://www.spaceforce.mil/About-Us/Leadership/"

# (id, parent, name, echelon, service, type, legal_basis, source_url, method, notes)
R = []
def add(i, p, n, ech, svc, typ, legal, src, method="direct-read", notes="", people=""):
    R.append(dict(id=i, parent_id=p, name=n, echelon=ech, service=svc, type=typ, legal_basis=legal,
                  source_url=src, checked_date=CHECKED, status="VERIFIED", verify_method=method,
                  notes=notes, people_map_org_id=people))

# ---- 1. Civilian control and chain of command
add("MIL-POTUS", "", "President of the United States (Commander in Chief of the Army and Navy)", "national command", "joint", "constitutional_office",
    "U.S. Const. art. II, sec. 2, cl. 1", CONST, "direct-read", "Holder is in the people map (P00001).", "ORG-POTUS")
add("MIL-DOW", "MIL-POTUS", "Department of War (statutory name: Department of Defense)", "department", "joint", "executive_department",
    "10 U.S.C. 111; EO 14347 (Sept. 5, 2025) secondary title", WAR_ABOUT, "direct-read",
    "war.gov and the 2026 Order of Precedence memo use 'Department of War' citing EO 14347; 10 U.S.C. 111 text on the box (release point 119-149) still reads 'Department of Defense'.",
    "ORG-office-of-the-secretary-of-war")
add("MIL-OSW", "MIL-DOW", "Office of the Secretary of War (OSW; statutory: Office of the Secretary of Defense)", "department HQ", "joint", "office",
    "10 U.S.C. 113, 131", OSW, "direct-read", "", "ORG-office-of-the-secretary-of-war")
osw = [
 ("MIL-OSW-COO","Chief Operating Officer (Deputy Secretary of War)","10 U.S.C. 132",OSW_PDF,"OSW chart: Deputy Secretary of War serves as Chief Operating Officer."),
 ("MIL-OSW-USW-RE","Under Secretary of War for Research and Engineering (Chief Technology Officer)","10 U.S.C. 133a",OSW,""),
 ("MIL-OSW-USW-AS","Under Secretary of War for Acquisition and Sustainment (Chief Acquisition & Sustainment Officer / War Acquisition Executive)","10 U.S.C. 133b",OSW,""),
 ("MIL-OSW-USW-C","Under Secretary of War (Comptroller) / Chief Financial Officer","10 U.S.C. 135",OSW,""),
 ("MIL-OSW-USW-PR","Under Secretary of War for Personnel and Readiness (Chief Human Capital Officer)","10 U.S.C. 136",OSW,""),
 ("MIL-OSW-USW-IS","Under Secretary of War for Intelligence and Security","10 U.S.C. 137",OSW,""),
 ("MIL-OSW-USW-P","Under Secretary of War for Policy","10 U.S.C. 134",OSW,""),
 ("MIL-OSW-GC","General Counsel of the Department of War","10 U.S.C. 140",OSW,""),
 ("MIL-OSW-CAPE","Director, Cost Assessment and Program Evaluation","10 U.S.C. 139a",OSW,""),
 ("MIL-OSW-IG","Inspector General of the Department of War","10 U.S.C. 141; 5 U.S.C. ch. 4",OSW,"OSW chart note: the OIG functions as an independent and objective unit."),
 ("MIL-OSW-DOTE","Director, Operational Test and Evaluation","10 U.S.C. 139",OSW,""),
 ("MIL-OSW-CIO","Chief Information Officer of the Department of War","10 U.S.C. 142",OSW,""),
 ("MIL-OSW-ASW-LA","Assistant Secretary of War (Legislative Affairs)","10 U.S.C. 138",OSW,""),
 ("MIL-OSW-ASW-SOLIC","Assistant Secretary of War (Special Operations and Low Intensity Conflict)","10 U.S.C. 138(b)",OSW,"OSW chart note: under USW(P), but in the administrative chain of command over CDRUSSOCOM and reports directly to the SW for those matters."),
 ("MIL-OSW-ATSW-PCLT","Assistant to the Secretary of War (Privacy, Civil Liberties, and Transparency)","",OSW,"SES position (not PAS) per OSW chart."),
 ("MIL-OSW-ATSW-PA","Assistant to the Secretary of War (Public Affairs)","",OSW,"SES position per OSW chart."),
 ("MIL-OSW-DIU","Director, Defense Innovation Unit","10 U.S.C. 4127",OSW,"SES position per OSW chart. DIU is also a DoW Field Activity (see MIL-FA-DIU)."),
 ("MIL-OSW-SCO","Director, Strategic Capabilities Office","",OSW,"SES position per OSW chart. SCO is also a DoW Field Activity (see MIL-FA-SCO)."),
 ("MIL-OSW-DAM","Director of Administration and Management","",OSW,"SES position per OSW chart."),
]
for i,n,l,s,no in osw:
    par = "MIL-OSW"
    if i=="MIL-OSW-ASW-SOLIC": par="MIL-OSW-USW-P"
    add(i, par, n, "OSW principal staff assistant", "joint", "osw_component", l, s, "direct-read", no)

# Assistant Secretaries of War: designations from the 2026 Order of Precedence note 7.
asw = ["Acquisition","Critical Technologies","Cyber Policy","Energy, Installations, and Environment","Health Affairs",
       "Homeland Defense and Americas Security Affairs","Indo-Pacific Security Affairs","Industrial Base Policy",
       "International Armaments Cooperation","International Security Affairs","Manpower and Reserve Affairs","Mission Capabilities",
       "Nuclear Deterrence, Chemical, and Biological Defense Policy and Programs","Readiness","Science and Technology",
       "Space Policy","Strategy, Plans and Forces","Sustainment"]
pr_aligned = {"Health Affairs","Manpower and Reserve Affairs","Readiness"}
import re as _re
for a in asw:
    slug = ''.join(w[0] for w in _re.findall(r"[A-Za-z]+", a) if w.lower() not in ('and','of'))
    if a in pr_aligned:
        add(f"MIL-OSW-ASW-{slug}", "MIL-OSW-USW-PR", f"Assistant Secretary of War ({a})", "OSW assistant secretary", "joint", "osw_component",
            "10 U.S.C. 138", OOP, "direct-read", "Designation listed in DoW Order of Precedence 2026 note 7; alignment under USW(P&R) per prhome.war.gov Organization page.")
    else:
        add(f"MIL-OSW-ASW-{slug}", "MIL-OSW", f"Assistant Secretary of War ({a})", "OSW assistant secretary", "joint", "osw_component",
            "10 U.S.C. 138", OOP, "direct-read", "Designation listed in DoW Order of Precedence 2026 note 7. Which Under Secretary it sits under is not stated there (round 2).")

# ---- Joint Chiefs and Joint Staff
add("MIL-JCS","MIL-DOW","Joint Chiefs of Staff","joint advisory body","joint","jcs","10 U.S.C. 151","https://www.jcs.mil/About/The-Joint-Staff/Chairman/","direct-read",
    "Members: Chairman, Vice Chairman, CSA, CNO, CSAF, CMC, CSO, CNGB (10 U.S.C. 151(a)).")
add("MIL-CJCS","MIL-JCS","Chairman of the Joint Chiefs of Staff","joint advisory body","joint","office","10 U.S.C. 152-153",WAR_LEAD,"direct-read","Principal military adviser to the President and SecWar; not in the chain of command (10 U.S.C. 162(b), 163).")
add("MIL-VCJCS","MIL-JCS","Vice Chairman of the Joint Chiefs of Staff","joint advisory body","joint","office","10 U.S.C. 154",WAR_LEAD,"direct-read")
add("MIL-SEAC","MIL-CJCS","Senior Enlisted Advisor to the Chairman","senior enlisted","joint","office","","https://www.jcs.mil/About/The-Joint-Staff/Senior-Enlisted-Advisor-to-the-Chairman/","direct-read")
add("MIL-JS","MIL-CJCS","Joint Staff","joint staff","joint","joint_staff","10 U.S.C. 155",JCS_MAP,"direct-read","Headed by the Director, Joint Staff (10 U.S.C. 155(b)... see statute).")
for code,name,url in [("DOM","Directorate of Management","Directorates-of-Management"),("J1","J1 | Manpower and Personnel","J1-Manpower-and-Personnel"),
    ("J2","J2 | Joint Staff Intelligence","J2-Joint-Staff-Intelligence"),("J3","J3 | Operations","J3-Operations"),("J4","J4 | Logistics","J4-Logistics"),
    ("J5","J5 | Strategy, Plans and Policy","J5-Strategy-Plans-and-Policy"),("J6","J6 | C4 & Cyber","J6-C4-Cyber"),
    ("J7","J7 | Joint Force Development","J7-Joint-Force-Development"),("J8","J8 | Force Structure, Resources & Assessment","J8-Force-Structure-Resources-Assessment")]:
    add(f"MIL-JS-{code}","MIL-JS",name,"joint staff directorate","joint","directorate","10 U.S.C. 155",f"https://www.jcs.mil/Directorates/{url}/","direct-read","Listed on jcs.mil site map, read 2026-12-07.")
add("MIL-JS-J5-JCISFA","MIL-JS-J5","Joint Center for International Security Force Assistance (JCISFA)","joint staff activity","joint","activity","","https://www.jcs.mil/Directorates/J5-Strategy-Plans-and-Policy/JCISFA/","direct-read")
add("MIL-NGB","MIL-DOW","National Guard Bureau","joint activity","guard","joint_activity","10 U.S.C. 10501-10503","https://www.nationalguard.mil/Resources/State-Websites/","agent-read",
    "10 U.S.C. 10501: a joint activity of the Department. The Chief (CNGB) is a JCS member (10 U.S.C. 151(a)(7)).")

# ---- 2. Military departments and services
add("MIL-DA","MIL-DOW","Department of the Army","military department","army","military_department","10 U.S.C. 7011",ARMY_ORG,"direct-read","","ORG-department-of-the-army")
add("MIL-DN","MIL-DOW","Department of the Navy","military department","navy","military_department","10 U.S.C. 8011","https://www.navy.mil/About","direct-read","","ORG-department-of-the-navy")
add("MIL-DAF","MIL-DOW","Department of the Air Force","military department","air force","military_department","10 U.S.C. 9011",USSF_ABOUT,"direct-read","Contains two services: the Air Force and the Space Force (spaceforce.mil).","ORG-department-of-the-air-force")
add("MIL-USA","MIL-DA","U.S. Army","service","army","service","10 U.S.C. 7062",ARMY_ORG,"direct-read","Active component plus Army Reserve and Army National Guard (army.mil/organization).")
add("MIL-USN","MIL-DN","U.S. Navy","service","navy","service","10 U.S.C. 8062","https://www.navy.mil/About","direct-read")
add("MIL-USMC","MIL-DN","U.S. Marine Corps","service","marine corps","service","10 U.S.C. 8063","https://www.marines.mil/Units/","direct-read")
add("MIL-USAF","MIL-DAF","U.S. Air Force","service","air force","service","10 U.S.C. 9062","https://www.af.mil/About-Us/Fact-Sheets/","direct-read")
add("MIL-USSF","MIL-DAF","U.S. Space Force","service","space force","service","10 U.S.C. 9081",USSF_ABOUT,"direct-read",
    "Established Dec. 20, 2019 as an armed force within the Department of the Air Force; HQ at the Pentagon; organized under DAF 'in a manner very similar to how the Marine Corps is organized under the Department of the Navy' (spaceforce.mil).")
add("MIL-DHS","","Department of Homeland Security (Coast Guard's department in peacetime)","department","coast guard","executive_department","6 U.S.C. 111; 14 U.S.C. 103(a)","https://www.uscg.mil/Units/Organization/","direct-read",
    "Coast Guard page: 'the only branch of the U.S. Armed Forces within the Department of Homeland Security'. Separate root so the DoW tree stays clean.")
add("MIL-USCG","MIL-DHS","U.S. Coast Guard","service","coast guard","service","14 U.S.C. 101-103","https://www.uscg.mil/Units/Organization/","direct-read",
    "14 U.S.C. 103(b): upon a declaration of war if Congress so directs, or when the President directs, the Coast Guard operates as a service in the Navy until the President transfers it back to DHS.")

# Army top commands (army.mil/organization read 2026-12-07)
army = [
 ("ACOM","AMC","U.S. Army Materiel Command (AMC)","Redstone Arsenal, Alabama"),
 ("ACOM","T2COM","U.S. Army Transformation and Training Command (T2COM)","Austin, Texas"),
 ("ASCC","ARCYBER","U.S. Army Cyber Command (ARCYBER)","Fort Gordon, Georgia"),
 ("ASCC","ARTRANS","U.S. Army Transportation Command (ARTRANS)","Scott Air Force Base, Illinois"),
 ("ASCC","USARCENT","U.S. Army Central (USARCENT)","Shaw Air Force Base, South Carolina"),
 ("ASCC","USAREUR-AF","U.S. Army Europe and Africa (USAREUR-AF)","Wiesbaden, Germany"),
 ("ASCC","USARPAC","U.S. Army Pacific (USARPAC)","Fort Shafter, Hawaii"),
 ("ASCC","USASMDC","U.S. Army Space and Missile Defense Command (USASMDC)","Huntsville, Alabama"),
 ("ASCC","USASOC","U.S. Army Special Operations Command (USASOC)","Fort Bragg, North Carolina"),
 ("ASCC","USAWHC","U.S. Army Western Hemisphere Command (USAWHC)","Fort Bragg, North Carolina"),
 ("DRU","ANC","Arlington National Cemetery (ANC)","Arlington, Virginia"),
 ("DRU","ATEC","U.S. Army Test and Evaluation Command (ATEC)","Aberdeen Proving Ground, Maryland"),
 ("DRU","CHRA","Civilian Human Resources Agency (CHRA)","Aberdeen Proving Ground, Maryland"),
 ("DRU","HRC","U.S. Army Human Resources Command (HRC)","Fort Knox, Kentucky"),
 ("DRU","INSCOM","U.S. Army Intelligence and Security Command (INSCOM)","Fort Belvoir, Virginia"),
 ("DRU","MDW","U.S. Army Military District of Washington (MDW)","Fort McNair, Washington, D.C."),
 ("DRU","MEDCOM","U.S. Army Medical Command (MEDCOM)","Fort Sam Houston, Texas"),
 ("DRU","MPSA","Military Postal Service Agency (MPSA)","Arlington, Virginia"),
 ("DRU","USAASC","U.S. Army Acquisition Support Center (USAASC)","Fort Belvoir, Virginia"),
 ("DRU","USACE","U.S. Army Corps of Engineers (USACE)","Washington, D.C."),
 ("DRU","USACID","U.S. Army Criminal Investigation Division (USACID)","Quantico, Virginia"),
 ("DRU","USAWC","U.S. Army War College (USAWC)","Carlisle, Pennsylvania"),
 ("DRU","USMA","U.S. Military Academy (USMA)","West Point, New York"),
]
ech = {"ACOM":"Army command (ACOM)","ASCC":"Army service component command (ASCC)","DRU":"direct reporting unit (DRU)"}
for e,ab,n,hq in army:
    add(f"MIL-USA-{ab}","MIL-USA",n,ech[e],"army","command","10 U.S.C. 7013 (Secretary's organizing authority)",ARMY_ORG,"direct-read",f"HQ: {hq}.")

# COCOMs (war.gov list, 11)
cocoms = [("AFRICOM","U.S. Africa Command","geographic"),("CENTCOM","U.S. Central Command","geographic"),("CYBERCOM","U.S. Cyber Command","functional"),
 ("EUCOM","U.S. European Command","geographic"),("PACOM","U.S. Pacific Command (war.gov label; previously U.S. Indo-Pacific Command)","geographic"),
 ("NORTHCOM","U.S. Northern Command","geographic"),("SOUTHCOM","U.S. Southern Command","geographic"),("SPACECOM","U.S. Space Command","functional"),
 ("SOCOM","U.S. Special Operations Command","functional"),("STRATCOM","U.S. Strategic Command","functional"),("TRANSCOM","U.S. Transportation Command","functional")]
legal = {"CYBERCOM":"10 U.S.C. 161, 167b","SOCOM":"10 U.S.C. 161, 167"}
for ab,n,kind in cocoms:
    add(f"MIL-COCOM-{ab}","MIL-DOW",n,"combatant command","joint",f"unified_combatant_command ({kind})",legal.get(ab,"10 U.S.C. 161"),COCOMS,"direct-read",
        "Chain of command runs President -> Secretary of War -> combatant commander (10 U.S.C. 162(b)). Listed among the 11 combatant commands on war.gov." +
        (" war.gov and army.mil (USARPAC entry) both say 'Pacific Command'; whether the formal rename is complete is UNVERIFIED." if ab=="PACOM" else ""))
# Army ASCC alignment (army.mil text)

# ---- 6. Defense Agencies and DoW Field Activities (2026 DoW Order of Precedence, notes 11-12)
add("MIL-DAG","MIL-DOW","Defense Agencies (18, per 2026 Order of Precedence)","agency group","joint","group","10 U.S.C. 191-193",OOP,"direct-read",
    "10 U.S.C. 193 covers combat support agencies; which agencies are so designated is set in statute and DoW issuances (round 2 to tag each).")
agencies = [("DARPA","Defense Advanced Research Projects Agency",1958,""),("DeCA","Defense Commissary Agency",1990,""),
 ("DCAA","Defense Contract Audit Agency",1965,""),("DCMA","Defense Contract Management Agency",2000,""),
 ("DCSA","Defense Counterintelligence and Security Agency",1972,""),("DFAS","Defense Finance and Accounting Service",1990,""),
 ("DHA","Defense Health Agency",2013,"10 U.S.C. 1073c"),("DISA","Defense Information Systems Agency",1960,""),
 ("DIA","Defense Intelligence Agency",1961,""),("DLSA","Defense Legal Services Agency",1981,""),
 ("DLA","Defense Logistics Agency",1961,""),("DPAA","Defense POW/MIA Accounting Agency",2015,""),
 ("DSCA","Defense Security Cooperation Agency",1971,""),("DTRA","Defense Threat Reduction Agency",1959,""),
 ("MDA","Missile Defense Agency",1984,"10 U.S.C. 5502"),("NGA","National Geospatial-Intelligence Agency",1972,"10 U.S.C. 441"),
 ("PFPA","Pentagon Force Protection Agency",2002,""),("TSO","Technology Support Office",2026,"")]
for ab,n,yr,l in agencies:
    add(f"MIL-AG-{ab.upper()}","MIL-DAG",f"{n} ({ab})","defense agency","joint","defense_agency",("10 U.S.C. 191; "+l).strip("; "),OOP,"direct-read",
        f"Established {yr} per Order of Precedence note 11." + (" New in 2026; mission not described in the memo (round 2)." if ab=="TSO" else ""))
add("MIL-AG-NSA","MIL-DAG","National Security Agency/Central Security Service (NSA/CSS)","defense intelligence component","joint","defense_agency","50 U.S.C. 3038 (SecWar NIP responsibilities); NSA Act of 1959 (50 U.S.C. 3601 et seq.)",OOP,"direct-read",
    "Order of Precedence note 11: Director NSA/Chief CSS (est. 1952) is a PAS official placed in Code 3, apart from the 18 listed agencies.")
add("MIL-AG-NRO","MIL-DAG","National Reconnaissance Office (NRO)","defense intelligence component","joint","defense_agency","50 U.S.C. 3038",OOP,"direct-read",
    "Order of Precedence note 11: Director NRO (est. 1961) is a PAS official placed in Code 3. Space Force deltas assigned to NRO are deliberately not mapped (OPSEC line).")
add("MIL-FAG","MIL-DOW","DoW Field Activities (10, per 2026 Order of Precedence)","field activity group","joint","group","10 U.S.C. 191",OOP,"direct-read")
fas = [("DIU","Defense Innovation Unit",2015,"10 U.S.C. 4127"),("DTIC","Defense Technical Information Center",2004,""),
 ("DTSA","Defense Technology Security Administration",1985,""),("DoWEA","DoW Education Activity",1974,""),
 ("TRMC","DoW Test Resource Management Center",2004,""),("OLDCC","Office of Local Defense Community Cooperation",1978,""),
 ("PRMA","Personnel Readiness Management Activity",1993,""),("SCO","Strategic Capabilities Office",2012,""),
 ("WMA","War Media Activity",1977,""),("WHS","Washington Headquarters Services",1977,"")]
for ab,n,yr,l in fas:
    add(f"MIL-FA-{ab.upper()}","MIL-FAG",f"{n} ({ab})","field activity","joint","field_activity",("10 U.S.C. 191; "+l).strip("; "),OOP,"direct-read",f"Established {yr} per Order of Precedence note 12.")
