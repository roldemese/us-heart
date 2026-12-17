from html import escape as E
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
TITLE = "The Living Oak"
UV = '<span class="uv">UNVERIFIED</span>'
TOC = []      # (key, label, title, subtitle, level)
_pages = {}
p = os.path.join(ROOT, 'raw', 'toc_pages.json')
if os.path.exists(p):
    _pages = json.load(open(p))

def page_of(key):
    return str(_pages.get(key, '–'))

def uvize(s):
    """Escape text and turn every literal UNVERIFIED into the badge."""
    return E(s).replace('UNVERIFIED', UV)

def chap(n, title, sub=''):
    key = f'c{n}'
    TOC.append((key, f'CHAPTER {n}', title, sub, 'chap'))
    return f'<h1 class="chap" id="{key}"><span class="cn">CHAPTER {n}</span>{E(title)}</h1>'

def part(roman, title, blurb):
    key = f'p{roman}'
    TOC.append((key, f'PART {roman}', title, '', 'part'))
    return (f'<section class="partpage" id="{key}"><div class="pk">PART {roman}</div>'
            f'<h1 class="pt">{E(title)}</h1><div class="prule"></div><p class="pb">{blurb}</p></section>')

def appx(letter, title):
    key = f'a{letter}'
    TOC.append((key, f'APPENDIX {letter}', title, '', 'appx'))
    return f'<h1 class="chap appx" id="{key}"><span class="cn2">APPENDIX {letter}</span>{E(title)}</h1>'

def front(key, title):
    TOC.append((key, '', title, '', 'front'))
    return f'<h1 class="front" id="{key}">{E(title)}</h1>'

def table(head, rows, cls='', widths=None, raw=False):
    """rows: list of lists. Cells are escaped unless raw=True (then caller provides HTML)."""
    cg = ''
    if widths: cg = '<colgroup>' + ''.join(f'<col style="width:{w}">' for w in widths) + '</colgroup>'
    th = ''.join(f'<th>{E(h)}</th>' for h in head)
    body = []
    for r in rows:
        if isinstance(r, tuple) and r and r[0] == '__sub__':
            body.append(f'<tr><td class="sub" colspan="{len(head)}">{E(r[1])}</td></tr>'); continue
        body.append('<tr>' + ''.join(f'<td>{c if raw else uvize(str(c))}</td>' for c in r) + '</tr>')
    return f'<table class="{cls}">{cg}<thead><tr>{th}</tr></thead><tbody>{"".join(body)}</tbody></table>'

def fig(svg, cap, src='', cls='diag'):
    s = f'<span class="src">{src}</span>' if src else ''
    return f'<figure class="{cls}">{svg}<figcaption>{cap}{s}</figcaption></figure>'

def kpis(items):
    """items: (big, label) — 4 per row."""
    rows = [items[i:i+4] for i in range(0, len(items), 4)]
    out = []
    for r in rows:
        out.append('<table class="kpi"><tr>' + ''.join(f'<td><div class="big">{b}</div>{l}</td>' for b, l in r) + '</tr></table>')
    return ''.join(out)

def n(x):
    return f'{x:,}'

OPENER_IMG = os.path.join(ROOT, 'img', 'space_opener.jpg')
OPENER_CREDIT = os.path.join(ROOT, 'img', 'space_opener_credit.txt')
NASA_CREDIT = ('Opening image: the Orion Nebula, one of the first images from NASA\'s Nancy Grace Roman Space Telescope, released Dec. 7, 2026. '
               'Credit: NASA, STScI, Caltech/IPAC; Image Processing: Joseph DePasquale (STScI), Robert Hurt (Caltech/IPAC), Alyssa Pagan (STScI), '
               'Dario Fadda (STScI), Maxime Rizzo (NASA Goddard). science.nasa.gov/mission/roman-space-telescope/first-images. Cropped.')
FALLBACK_CREDIT = 'Image: NASA, STScI, Caltech/IPAC (Nancy Grace Roman Space Telescope, Carina Nebula Complex, released Dec 7, 2026)'

def opener_choice():
    if os.path.exists(OPENER_IMG):
        cred = open(OPENER_CREDIT).read().strip() if os.path.exists(OPENER_CREDIT) else FALLBACK_CREDIT
        return 'img/space_opener.jpg', cred
    return 'img/space_opener_nasa.jpg', NASA_CREDIT

def space_opener():
    img, cred = opener_choice()
    return (f'<section class="opener"><img src="{img}"><div class="oshade"></div>'
            '<div class="otext"><div class="okick">CHAPTER 10</div><div class="otitle">The United States Space Force</div>'
            '<div class="orule"></div><div class="osub">In, from, and to space.</div></div>'
            f'<div class="ocap">{E(cred)}</div></section>')
