from common import *


def howto():
    h = [front('howto', 'How to use this report')]
    h.append('<p class="lede">This page is for a reader who has this report in front of them with nothing else to go on. Part A explains how to read the report. Part B suggests a first order of steps for putting the structure it describes to work.</p>')
    h.append('<h2>Part A. How to read it</h2>')
    h.append('<p><b>What this report is.</b> A sourced map of the United States government, civilian and military, as public official sources describe it. It shows who holds which seat, which law puts them there, and how sure we are of each record. It is a reference, not legal advice, and it describes no non-public continuity plans.</p>')
    h.append('<p><b>How it is organized.</b> The contents page lists everything. <b>At a Glance</b> gives the totals and the labels. <b>Part I, The Civilian Side</b> (Chapters 1\u20136) starts from the Constitution and the three branches, then the executive departments, key seats, the line of succession, the people map and how civilian records are checked. <b>Part II, The Military Side</b> (Chapters 7\u201318) covers the chain of command, the Joint Chiefs, the services and the Space Force, the combatant commands, echelons, the reserves and Guard, defense agencies, installations, headcounts, the legal backbone and who commands in a crisis. <b>Part III</b> (Chapter 19) shows where the two sides join. <b>Appendices A\u2013F</b> give the method, the fact-check results, the UNVERIFIED list, the OPSEC line, the open items and the sources.</p>')
    h.append('<table class="legendt small"><tr><th>Label</th><th>What it means</th></tr>'
             '<tr><td class="lt-f"><b>VERIFIED</b></td><td>An official source states it. On the civilian side, VERIFIED-2 means two official pages agree and VERIFIED-1 means one does.</td></tr>'
             '<tr><td class="lt-u"><b>UNVERIFIED</b></td><td>Not yet shown by an official source we read. The mark stays until a source settles it. It is a gap in the record, not a finding that the thing is false.</td></tr>'
             '<tr><td><b>yes</b> (parent link)</td><td>An official page states which command or office the unit sits under. Only then can the row be VERIFIED.</td></tr>'
             '<tr><td><b>implied</b> (parent link)</td><td>A listing, menu or wording points to the parent without stating it. The row stays UNVERIFIED.</td></tr>'
             '<tr><td><b>unchecked</b> (parent link)</td><td>No official page we read settles the parent. The row stays UNVERIFIED.</td></tr>'
             '<tr><td><b>n/a</b> (parent link)</td><td>The row is a top-level root, so there is no parent to check.</td></tr>'
             '<tr><td><b>ACTING / PTDO / VACANT</b></td><td>Acting: serving in a vacant office under the Vacancies Act. PTDO: performing the duties of an office someone else still holds. Vacant: the seat is empty as of the date checked.</td></tr></table>')
    h.append('<p><b>Charts and totals.</b> Every number is computed from the source files by the report\u2019s build script. The bar charts in Appendix A split the military organizations by how each was sourced (verify_method) and by its parent-link grade (parent_check). The numbers under the At a Glance boxes are counts, and each box says what it counts.</p>')
    h.append('<p><b>Sources and dates.</b> Each record carries a source link and a checked date (Pacific calendar days). The chapters end with a source line, and Appendix F lists the main sources.</p>')
    h.append('<p><b>Tracing a unit or office.</b> Find it by name or ID in the military tree or a chapter table. Its row gives the parent, the status, the parent-link grade and the source. The row\u2019s notes quote the evidence, and the saved pages behind the grades are kept in the military folder (raw/pc/). IDs are stable: a retired ID is listed in the ID registry with its replacement, and the crosswalk maps old IDs to new ones (Appendix A).</p>')
    h.append('<p><b>Open items.</b> Appendix E lists what is still open, including the parent links still unchecked and the parent calls the owner decided on Dec 9, 2026.</p>')
    h.append('<h2>Part B. Early suggested steps to implement and ignite the USA tree</h2>')
    h.append('<p class="note">A suggested order of first moves, drawn only from what this report records. It is a reading order for the structure, not a plan of operations and not legal advice.</p>')
    h.append('<ol class="moves">'
             '<li><b>Establish who holds lawful authority.</b> Start from the Constitution: Article I creates Congress, Article II the President and Article III the federal courts, and the President is Commander in Chief (Chapter 1, and civilian control in Chapter 19).</li>'
             '<li><b>Confirm the line of succession.</b> Read the 18 steps under 3 U.S.C. 19 and check each against its confirmation, eligibility and impeachment marks; most eligibility marks are still UNVERIFIED (Chapter 4).</li>'
             '<li><b>Restore each branch\u2019s quorum and basics.</b> A majority of each House is a quorum, the House has a provisional-quorum rule after a catastrophe, and any 6 of the 9 justices are a quorum (Chapter 1).</li>'
             '<li><b>Stand up agency successors.</b> Use the agency orders of succession, the department statutes and the Vacancies Act rules recorded in the civilian files (Chapter 5 lists them; the Navy and Army acting seats are in Chapter 19).</li>'
             '<li><b>Resume essential functions.</b> Use the 8 National Essential Functions and how agencies find their own, as recorded in the essential-functions file listed in Chapter 5.</li>'
             '<li><b>Link states.</b> Use California as the worked example of state continuity (Chapter 5), and remember the Guard\u2019s three statuses and that federal call-ups go through the governors (Chapter 18).</li>'
             '<li><b>Verify and fill the gaps.</b> Work through Appendix E and the UNVERIFIED list in Appendix C, starting with the parent links still unchecked, and keep every mark until a source settles it.</li>'
             '</ol>')
    return ''.join(h)
