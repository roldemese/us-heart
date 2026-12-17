from common import *

def toc_html():
    out = ['<h1 class="front" id="toc">Contents</h1><div class="toc">']
    for key, lab, title, sub, lvl in TOC:
        if lvl == 'part':
            out.append(f'<div class="part"><span>{E(lab)} · {E(title.upper())}</span><span>{page_of(key)}</span></div>')
        elif lvl == 'front':
            out.append(f'<div class="row"><span class="n"></span><span class="t">{E(title)}</span><span class="p">{page_of(key)}</span></div>')
        else:
            nlab = lab.replace('CHAPTER ', '').replace('APPENDIX ', '')
            out.append(f'<div class="row"><span class="n">{E(nlab)}</span><span class="t">{E(title)}</span><span class="p">{page_of(key)}</span></div>')
    out.append('</div>')
    return ''.join(out)

def glance(D):
    h = [front('glance', 'At a Glance')]
    h.append('<p class="lede">This is everything we hold on the American heart of the Ember Oak: the civilian government in one part, the armed forces in another, and the places where they join. It comes from public, official sources only, and every record carries its source and the date it was checked.</p>')
    h.append('<h2>The civilian side</h2>')
    h.append(kpis([('57', 'entries in the federal tree, across all three branches'), ('18', 'steps in the line of succession; 15 of 15 confirmations VERIFIED'), (n(D['pm_orgs']), 'executive organizations in the people map'), (n(D['pm_holders']), 'named holders of public posts')]))
    h.append('<h2>The military side, and how much to trust it</h2>')
    st = D['stats_mil']
    h.append(kpis([(str(st['orgs']), 'organizations, from the President down to wing level'), (str(st['leaders']), f'senior seats, {st["leaders_named"]} of them named'), ('11', 'combatant commands, all 33 command seats VERIFIED'), (str(st['legal_backbone']), 'statute sections read from the official U.S. Code'),
                   ('532', 'installations by name and state'), ('172', 'Guard armories, rolled up by state'), (n(1353008), 'on active duty, all six services (Oct. 31, 2026)'), (n(10834), 'Guardians on active duty in the Space Force')]))
    h.append(kpis([('1 of 38', 'hard errors in the round-1 fact-check sample (fixed)'), ('0 of 42', 'errors in the round-2 sample'), (str(sum(1 for k in ('orgs','leaders','inst','hc','lb') for r in D[k] if r['status'] == 'UNVERIFIED')) + ' + ' + str(D['gs_status']['UNVERIFIED']), 'military rows still UNVERIFIED, plus 4 Guard rows'), (f"{D['org_parent']['unchecked']} ({sum(1 for r in D['orgs'] if r['parent_check'] == 'unchecked' and not r['id'].startswith('MIL-GEN-'))} real)", 'parent links still unchecked after round 3d')]))
    h.append('<h2>How to read this report</h2>')
    h.append('<table class="legendt"><tr><td class="lt-f">VERIFIED</td><td>An official source states it. On the civilian side VERIFIED-2 means two official pages agree, and VERIFIED-1 means one does.</td></tr>'
             '<tr><td class="lt-u">UNVERIFIED</td><td>Not yet shown by an official source we read. The mark is kept, never dropped, until a source settles it.</td></tr>'
             '<tr><td class="lt-p">ACTING / PTDO</td><td>Acting means serving in a vacant office under the Vacancies Act. PTDO means performing the duties of an office that someone else still holds.</td></tr>'
             '<tr><td class="lt-a">VACANT</td><td>The seat is empty as of the date checked.</td></tr></table>')
    h.append('<p class="note">All dates are Pacific time. "Department of War" and "Secretary of War" are secondary titles under EO 14347, and the statutory names (Defense) are used where the law is quoted. Nothing in this report locates a unit below wing level, describes a deployment or gives coordinates. Appendix D sets out the full OPSEC line.</p>')
    return '<div class="glance">' + ''.join(h) + '</div>'
