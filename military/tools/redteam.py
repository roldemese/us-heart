"""Red-team fact-check sample, 2026-12-07 PT. Each row: a record re-read against the official page
(saved in raw/redteam/ or raw/cocom/ or raw/dmdc/). result: OK | ERROR (official page contradicts) |
UNSUPPORTED (cited page does not support one field; field flagged in the record notes)."""
import csv, os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S=[
("leaders.csv","Acting Secretary of the Army = Adam R. Telle","army.mil/leaders","OK","raw/redteam/army_leaders.md"),
("leaders.csv","Under Secretary of the Army = Michael Obadal","army.mil/leaders","OK","raw/redteam/army_leaders.md"),
("leaders.csv","Chief of Staff of the Army = vacant","army.mil/leaders","OK","Page shows placeholder 'currently vacant position'."),
("leaders.csv","VCSA = Gen. Christopher C. LaNeve","army.mil/leaders","OK",""),
("leaders.csv","SMA = Michael R. Weimer","army.mil/leaders","OK",""),
("leaders.csv","Acting SecNav = Hung Cao","navy.mil bio 4156165","OK","Assumed duties Apr. 22, 2026; bio says he was previously Under Secretary (supports USN vacancy row)."),
("leaders.csv","CSO = Gen. Douglas A. Schiess","spaceforce.mil bio","OK",""),
("leaders.csv","CMSSF = John F. Bentivegna","spaceforce.mil bio","OK",""),
("leaders.csv","Commander CFC = Lt. Gen. Gregory J. Gagnon","ussf-cfc bio","OK",""),
("leaders.csv","Commander S4S/CJFSCC = Lt. Gen. Dennis O. Bythewood","spaceforce.mil S4S page","OK",""),
("orgs.csv","S4S HQ = Vandenberg SFB","spaceforce.mil S4S page","UNSUPPORTED","S4S page read does not state the HQ."),
("leaders.csv","CENTCOM commander = Adm. Brad Cooper","centcom.mil","OK",""),
("leaders.csv","CENTCOM deputy = Lt. Gen. Patrick D. Frank","centcom.mil","OK",""),
("leaders.csv","CENTCOM SEL = Fleet Master Chief Lateef N. Compton","centcom.mil","OK",""),
("leaders.csv","SPACECOM commander = Gen. Stephen N. Whiting","spacecom.mil/Leaders","OK",""),
("leaders.csv","SPACECOM deputy = Lt. Gen. Richard L. Zellmann","spacecom.mil/Leaders","OK",""),
("leaders.csv","TRANSCOM commander = Gen. Randall Reed","ustranscom.mil","OK",""),
("leaders.csv","CJCS = Gen. Dan Caine","jcs.mil bio","OK",""),
("leaders.csv","CNGB = Gen. Steven S. Nordhaus","nationalguard.mil","OK",""),
("leaders.csv","VCNGB = Gen. Thomas M. Carden Jr.","nationalguard.mil/VCNGB","OK",""),
("leaders.csv","Commandant USCG = Adm. Kevin E. Lunday","uscg.mil bio","OK",""),
("orgs.csv","3rd Infantry Division parent = III Armored Corps (agent)","XVIII Airborne Corps page","ERROR","XVIII Airborne Corps page lists 3ID; fixed to XVIII."),
("orgs.csv","4th Infantry Division parent = III Armored Corps (agent)","III Armored Corps page","UNSUPPORTED","Not on III Corps page; parent set UNVERIFIED."),
("orgs.csv","Mission Delta 2 at Peterson SFB under CFC","ussf-cfc fact sheet","UNSUPPORTED","HQ confirmed; parent implied only by the CFC site hosting the page."),
("orgs.csv","Space Launch Delta 30 at Vandenberg under SSC","vandenberg.spaceforce.mil","OK",""),
("orgs.csv","Space Delta 1 at Vandenberg under STARCOM","starcom.spaceforce.mil","OK",""),
("orgs.csv","U.S. Seventh Fleet at Yokosuka under PACFLT","c7f.navy.mil","UNSUPPORTED","HQ confirmed; parent PACFLT not stated on page."),
("orgs.csv","USCG Northeast District, Boston, under Atlantic Area","atlanticarea.uscg.mil","OK",""),
("orgs.csv","Fifteenth Air Force at Shaw AFB under ACC","af.mil fact sheet","OK",""),
("orgs.csv","3rd MAW at MCAS Miramar under I MEF","3rdmaw.marines.mil","OK",""),
("orgs.csv","I MEF at Camp Pendleton under MARFORPAC","imef.marines.mil/Contact-Us","UNSUPPORTED","Contact page read does not state HQ or parent."),
("orgs.csv","Military Sealift Command = TRANSCOM component","ustranscom.mil components","OK",""),
("orgs.csv","Air Mobility Command = TRANSCOM component","ustranscom.mil components","OK",""),
("orgs.csv","JECC = TRANSCOM subordinate command","ustranscom.mil components","OK",""),
("headcounts.csv","Army active duty 457,313 (Oct 31, 2026)","DMDC PDF","OK",""),
("headcounts.csv","Space Force active duty 10,834 (Oct 31, 2026)","DMDC PDF","OK",""),
("headcounts.csv","Selected Reserve DoD total 761,238 (Oct 31, 2026)","DMDC PDF","OK",""),
("headcounts.csv","FY26 NDAA Space Force end strength 10,400","PL 119-60 sec. 401","OK",""),
]
with open(os.path.join(ROOT,'redteam_sample.csv'),'w',newline='') as f:
    w=csv.writer(f); w.writerow(["n","file","claim","checked_against","result","notes","checked_date"])
    for i,r in enumerate(S,1): w.writerow([i,r[0],r[1],r[2],r[3],r[4],"2026-12-07"])
n=len(S); e=sum(r[3]=="ERROR" for r in S); u=sum(r[3]=="UNSUPPORTED" for r in S)
print(f"sample={n} errors={e} ({100*e/n:.1f}%) unsupported_field={u} ({100*u/n:.1f}%) any_defect={(e+u)} ({100*(e+u)/n:.1f}%)")
