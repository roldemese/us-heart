"""Round-2 hand-entered, sourced data. Every entry cites the page it came from (read 2026-12-07 PT)."""
TODAY = "2026-12-07"
SNDL = "https://www.secnav.navy.mil/doni/PublishingImages/Pages/SNDL/REF%20B%20Administrative%20Organization%20of%20the%20Operating%20Force%20of%20the%20U.S.%20Navy.pdf"
SNDL_NOTE = "OPNAVINST 5400.45B (10 Dec 2024), SNDL Ref B, chain-of-command listing"
CPF = "https://www.cpf.navy.mil/about-us/"
USC = lambda t, s: f"https://uscode.house.gov/view.xhtml?req=granuleid:USC-prelim-title{t}-section{s}&num=0&edition=prelim"

# parent-link upgrades: org id -> (parent_check, evidence url, note, regex that must appear in the saved page copy (file under raw/pc) or None)
N = "MIL-USN-"
PC_RULES = []
def rule(i, evidence, note, file=None, rx=None, new_parent=None, value="yes"):
    PC_RULES.append(dict(id=i, evidence=evidence, note=note, file=file, rx=rx, new_parent=new_parent, value=value))

# --- Navy: OPNAVINST 5400.45B (echelon listing). The document is saved as raw/pc/sndlb.md.
for i, rx, nm in [
    (N+"U-S-FLEET-FORCES-COMMAND", r"COMMANDER, U\.S\. FLEET FORCES COMMAND", "USFF"),
    (N+"U-S-PACIFIC-FLEET", r"COMMANDER, U\.S\. PACIFIC FLEET", "PACFLT"),
    (N+"U-S-NAVAL-FORCES-EUROPE-AFRICA", r"COMMANDER, U\.S\. NAVAL\s+\**FORCES AFRICA", "NAVEUR-NAVAF"),
    (N+"U-S-FLEET-CYBER-COMMAND", r"COMMANDER, U\.S\. FLEET CYBER COMMAND", "FCC"),
    (N+"NAVCENT", r"COMMANDER U\.S\. NAVAL FORCES CENTRAL COMMAND", "NAVCENT"),
    (N+"USNR-NAVRESFOR", None, "")]:
    pass
SNDL_E2 = [(N+"U-S-FLEET-FORCES-COMMAND", r"COMMANDER, U\.S\. FLEET FORCES COMMAND"),
           (N+"U-S-PACIFIC-FLEET", r"COMMANDER, U\.S\. PACIFIC FLEET"),
           (N+"U-S-NAVAL-FORCES-EUROPE-AFRICA", r"COMUSNAVEUR"),
           (N+"U-S-FLEET-CYBER-COMMAND", r"COMMANDER, U\.S\. FLEET CYBER COMMAND"),
           (N+"NAVCENT", r"COMMANDER U\.S\. NAVAL FORCES CENTRAL COMMAND"),
           ("MIL-USNR-NAVRESFOR", r"NAVY RESERVE FORCE"),
           (N+"NAVAL-SEA-SYSTEMS-COMMAND", r"COMMANDER, NAVAL SEA SYSTEMS COMMAND")]
for i, rx in SNDL_E2:
    rule(i, SNDL, SNDL_NOTE + ": listed at Echelon 2, i.e. reporting to the Chief of Naval Operations (parent = the Navy).", "sndlb.md", rx)
SNDL_E3 = [(N+"U-S-SECOND-FLEET", N+"U-S-FLEET-FORCES-COMMAND", r"COMMANDER, U\. S\. SECOND FLEET"),
           (N+"NAVAL-INFORMATION-FORCES", N+"U-S-FLEET-FORCES-COMMAND", r"COMMANDER, NAVAL INFORMATION FORCES"),
           (N+"NAVAL-SUBMARINE-FORCES", N+"U-S-FLEET-FORCES-COMMAND", r"COMMANDER, SUBMARINE FORCE, ATLANTIC"),
           (N+"NAVAL-AIR-FORCE-ATLANTIC", N+"U-S-FLEET-FORCES-COMMAND", r"COMMANDER, NAVAL AIR FORCE, ATLANTIC"),
           (N+"NAVAL-SURFACE-FORCE-ATLANTIC", N+"U-S-FLEET-FORCES-COMMAND", r"COMMANDER, NAVAL SURFACE FORCE, ATLANTIC"),
           (N+"NAVY-EXPEDITIONARY-COMBAT-COMMAND", N+"U-S-FLEET-FORCES-COMMAND", r"COMMANDER, NAVY EXPEDITIONARY COMBAT COMMAND"),
           (N+"U-S-THIRD-FLEET", N+"U-S-PACIFIC-FLEET", r"COMMANDER, U\.S\. THIRD FLEET"),
           (N+"U-S-SEVENTH-FLEET", N+"U-S-PACIFIC-FLEET", r"COMMANDER, U\.S\. SEVENTH FLEET"),
           (N+"NAVAL-AIR-FORCES", N+"U-S-PACIFIC-FLEET", r"NAVAL AIR FORCE, U\.S\. PACIFIC FLEET"),
           (N+"NAVAL-SUBMARINE-FORCES-PACIFIC", N+"U-S-PACIFIC-FLEET", r"COMMANDER, SUBMARINE FORCE U\.S\. PACIFIC FLEET"),
           (N+"NAVAL-SURFACE-FORCES-U-S-PACIFIC-FLEET", N+"U-S-PACIFIC-FLEET", r"COMMANDER, NAVAL SURFACE FORCES"),
           (N+"U-S-SIXTH-FLEET", N+"U-S-NAVAL-FORCES-EUROPE-AFRICA", r"COMMANDER, U\.S\. SIXTH FLEET"),
           (N+"U-S-FIFTH-FLEET", N+"NAVCENT", r"COMMANDER, U\.S\. FIFTH FLEET"),
           (N+"U-S-TENTH-FLEET", N+"U-S-FLEET-CYBER-COMMAND", r"COMMANDER, U\.S\. TENTH FLEET"),
           (N+"U-S-FOURTH-FLEET", N+"NAVSOUTH", r"COMMANDER, U\.S\. FOURTH FLEET")]
for i, par, rx in SNDL_E3:
    rule(i, SNDL, SNDL_NOTE + f": listed at Echelon 3 under its Echelon 2 parent ({par[4:]}).", "sndlb.md", rx, new_parent=par)
# --- Air Force: MAJCOM unit pages listing the numbered air forces / wings (saved under raw/pc)
for i, f, rx, url in [
    ("MIL-USAF-FIRST-AIR-FORCE", "acc.md", r"1st Air Force", "https://www.acc.af.mil/Units/"),
    ("MIL-USAF-NINTH-AIR-FORCE", "acc.md", r"Ninth Air Force", "https://www.acc.af.mil/Units/"),
    ("MIL-USAF-TWELFTH-AIR-FORCE", "acc.md", r"Twelfth Air Force", "https://www.acc.af.mil/Units/"),
    ("MIL-USAF-SIXTEENTH-AIR-FORCE", "acc.md", r"Sixteenth Air Force", "https://www.acc.af.mil/Units/"),
    ("MIL-USAF-EIGHTEENTH-AIR-FORCE", "amc.md", r"18th Air Force", "https://www.amc.af.mil/Units/"),
    ("MIL-USAF-TWENTY-FIRST-AIR-FORCE", "amc.md", r"21st Air Force", "https://www.amc.af.mil/Units/"),
    ("MIL-USAF-EIGHTH-AIR-FORCE", "afgsc.md", r"8th Air Force", "https://www.afgsc.af.mil/Units/"),
    ("MIL-USAF-TWENTIETH-AIR-FORCE", "afgsc.md", r"20th Air Force", "https://www.afgsc.af.mil/Units/"),
    ("MIL-USAF-FOURTH-AIR-FORCE", "afrc.md", r"4th Air Force", "https://www.afrc.af.mil/Units/"),
    ("MIL-USAF-TENTH-AIR-FORCE", "afrc.md", r"10th Air Force", "https://www.afrc.af.mil/Units/"),
    ("MIL-USAF-TWENTY-SECOND-AIR-FORCE", "afrc.md", r"22nd Air Force", "https://www.afrc.af.mil/Units/")]:
    rule(i, url, "The parent MAJCOM's own Units page lists this numbered air force.", f, rx)
# --- Marine Corps: III MEF page, Major Subordinate Commands
for i, rx in [("MIL-USMC-3RD-MARINE-DIVISION", r"3rd Marine Division"), ("MIL-USMC-1ST-MARINE-AIRCRAFT-WING", r"1st Marine Aircraft Wing"),
              ("MIL-USMC-3RD-MARINE-LOGISTICS-GROUP", r"3rd Marine Logistics Group")]:
    rule(i, "https://www.iiimef.marines.mil/", "III MEF site, 'Major Subordinate Commands' menu, lists this unit.", "iiimef.md", rx)
# --- Space Force
for i in ["MD2", "MD3", "MD4", "MD6", "MD8", "MD9", "MD31"]:
    rule("MIL-USSF-" + i, "https://www.ussf-cfc.spaceforce.mil/About-Us/Fact-Sheets/", "CFC fact-sheet index lists this delta; the index describes the CFC deltas and squadrons graphic as the units that make up USSF Combat Forces Command.", "cfc_fs.md", r"Mission Delta " + i[2:] + r"\b")
for i in ["DEL10", "DEL11", "DEL12", "DEL13"]:
    rule("MIL-USSF-" + i, "https://www.starcom.spaceforce.mil/About-Us/Units/", "STARCOM 'Deltas' page lists this delta.", "starcom_units.md", r"Space Delta " + i[3:] + r"\b")
rule("MIL-USSF-DEL5", "https://www.spaceforces-space.mil/About-S4S/Warfighting-Units/", "S4S Warfighting Units page: the command consists of a headquarters staff, two Command and Control Deltas (Delta 5 and Delta 15) and operations centers.", "s4s_units.md", r"Delta 5")
rule("MIL-USSF-DEL15", "https://www.spaceforces-space.mil/About-S4S/Warfighting-Units/", "S4S Warfighting Units page: the command consists of a headquarters staff, two Command and Control Deltas (Delta 5 and Delta 15) and operations centers.", "s4s_units.md", r"Delta 15")
# --- Coast Guard district pages
for i, f, rx, url in [
    ("MIL-USCG-NORTHEAST-DISTRICT", "lantarea.md", r"Northeast District", "https://www.atlanticarea.uscg.mil/Our-Organization/"),
    ("MIL-USCG-EAST-DISTRICT", "lantarea.md", r"East District", "https://www.atlanticarea.uscg.mil/Our-Organization/"),
    ("MIL-USCG-SOUTHEAST-DISTRICT", "lantarea.md", r"Southeast District", "https://www.atlanticarea.uscg.mil/Our-Organization/"),
    ("MIL-USCG-HEARTLAND-DISTRICT", "lantarea.md", r"Heartland District", "https://www.atlanticarea.uscg.mil/Our-Organization/"),
    ("MIL-USCG-GREAT-LAKES-DISTRICT", "lantarea.md", r"Great Lakes District", "https://www.atlanticarea.uscg.mil/Our-Organization/"),
    ("MIL-USCG-SOUTHWEST-DISTRICT", "pacarea.md", r"Southwest District", "https://www.pacificarea.uscg.mil/Our-Organization/"),
    ("MIL-USCG-NORTHWEST-DISTRICT", "pacarea.md", r"Northwest District", "https://www.pacificarea.uscg.mil/Our-Organization/"),
    ("MIL-USCG-OCEANIA-DISTRICT", "pacarea.md", r"Oceania District", "https://www.pacificarea.uscg.mil/Our-Organization/"),
    ("MIL-USCG-ARCTIC-DISTRICT", "pacarea.md", r"Arctic District", "https://www.pacificarea.uscg.mil/Our-Organization/")]:
    rule(i, url, "The area's 'Our Organization' page lists this district.", f, rx)
# --- National Guard Bureau (statute)
rule("MIL-NGB", USC(10, 10501), "10 U.S.C. 10501(a): the National Guard Bureau is in the Department of Defense, a joint activity of the Department.", None, None)
rule("MIL-NGB-ARMY-NATIONAL-GUARD", USC(10, 10506), "10 U.S.C. 10506(a)(1)(A): a Director, Army National Guard is assigned to the National Guard Bureau.", None, None)
rule("MIL-NGB-AIR-NATIONAL-GUARD", USC(10, 10506), "10 U.S.C. 10506(a)(1)(B): a Director, Air National Guard is assigned to the National Guard Bureau.", None, None)
JFHQ_NOTE = ("10 U.S.C. 10501(b): the Bureau is the channel of communications on National Guard matters between the Departments of the Army and Air Force and the several States. "
             "This is a channel of communication, not a command line; the Governor commands the Guard in state status (32 U.S.C. 314 and the state's law).")

# tags for rows we deliberately keep unchecked, with the reason
KEEP_UNCHECKED = {
    "MIL-USN-NAVSPACE": "Kept unchecked per Fellowship (Roldemese: component != parent). OPNAVINST 5400.45B lists Commander, Naval Space Command at Echelon 2 and says the Commander of Fleet Cyber Command is dual-hatted as head of Naval Space Command (UIC 4840A); the FCC and NAVSPACE pages describe one command, so the parent link is left for a later pass.",
    "MIL-USN-MSC": "Kept unchecked per Fellowship (component != parent). OPNAVINST 5400.45B lists Commander, Military Sealift Command at Echelon 3 inside the U.S. Fleet Forces Command block (not directly under the Navy), so the current parent of MIL-USN may be wrong; resolve with Roldemese.",
    "MIL-USAR-USARC": "USARC's own page says it is a Major Subordinate Command of FORSCOM (10 U.S.C. 10171 describes it as a separate Army command). The page text may predate the 2025-26 Army reorganization, so the parent link is left unchecked.",
}
