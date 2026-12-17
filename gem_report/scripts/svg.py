"""Small SVG helpers: bar charts and box diagrams, all plain SVG so they print sharp."""
from html import escape as E
NAVY='#0B2545'; NAVY2='#13315C'; GOLD='#C9A227'; TEAL='#2A7F82'; RUST='#B5532A'; GREY='#6B7785'; LIGHT='#EEF1F4'; SKY='#5B8DB8'
FONT='font-family="Inter, sans-serif"'

def fmt(n):
    return f"{n:,}" if isinstance(n, int) else str(n)

def hbar(items, width=640, bar_h=16, gap=6, label_w=230, color=NAVY, value_fmt=fmt, note=None, colors=None):
    """items: list of (label, value). Returns an SVG string."""
    vmax = max(v for _, v in items) or 1
    h = len(items) * (bar_h + gap) + 8
    plot = width - label_w - 70
    out = [f'<svg viewBox="0 0 {width} {h}" xmlns="http://www.w3.org/2000/svg" {FONT}>']
    for k, (lab, v) in enumerate(items):
        y = 4 + k * (bar_h + gap)
        w = max(1.5, plot * v / vmax)
        c = colors[k] if colors else color
        out.append(f'<text x="{label_w-8}" y="{y+bar_h*0.72}" font-size="10" text-anchor="end" fill="#1d2b3a">{E(lab)}</text>')
        out.append(f'<rect x="{label_w}" y="{y}" width="{w:.1f}" height="{bar_h}" rx="2" fill="{c}"/>')
        out.append(f'<text x="{label_w+w+5:.1f}" y="{y+bar_h*0.72}" font-size="9.5" font-weight="700" fill="{NAVY}">{E(value_fmt(v))}</text>')
    out.append('</svg>')
    return ''.join(out)

def pair_bars(rows, width=640, label_w=150, a_lab='Actual', b_lab='Authorized'):
    """rows: (label, a, b). Two bars per row."""
    vmax = max(max(a, b) for _, a, b in rows)
    bh = 11; gap = 10; plot = width - label_w - 80
    h = len(rows) * (2 * bh + 2 + gap) + 30
    out = [f'<svg viewBox="0 0 {width} {h}" xmlns="http://www.w3.org/2000/svg" {FONT}>']
    out.append(f'<rect x="{label_w}" y="2" width="10" height="10" fill="{NAVY}"/><text x="{label_w+14}" y="11" font-size="9.5">{E(a_lab)}</text>')
    out.append(f'<rect x="{label_w+190}" y="2" width="10" height="10" fill="{GOLD}"/><text x="{label_w+204}" y="11" font-size="9.5">{E(b_lab)}</text>')
    for k, (lab, a, b) in enumerate(rows):
        y = 24 + k * (2 * bh + 2 + gap)
        out.append(f'<text x="{label_w-8}" y="{y+bh+4}" font-size="10" text-anchor="end">{E(lab)}</text>')
        for j, (v, c) in enumerate(((a, NAVY), (b, GOLD))):
            w = plot * v / vmax; yy = y + j * (bh + 2)
            out.append(f'<rect x="{label_w}" y="{yy}" width="{w:.1f}" height="{bh}" rx="1.5" fill="{c}"/>')
            out.append(f'<text x="{label_w+w+4:.1f}" y="{yy+bh-2}" font-size="8.8" font-weight="700" fill="{NAVY}">{fmt(v)}</text>')
    out.append('</svg>')
    return ''.join(out)

def stack(rows, width=640, label_w=120, keys=None, colors=None):
    """rows: (label, {key: n}). 100% stacked bars with counts printed inside."""
    bh = 18; gap = 8
    h = len(rows) * (bh + gap) + 30
    plot = width - label_w - 50
    out = [f'<svg viewBox="0 0 {width} {h}" xmlns="http://www.w3.org/2000/svg" {FONT}>']
    lx = label_w
    for k, c in zip(keys, colors):
        out.append(f'<rect x="{lx}" y="2" width="10" height="10" fill="{c}"/><text x="{lx+14}" y="11" font-size="9.5">{E(k)}</text>')
        lx += 14 + 7 * len(k) + 22
    for r, (lab, d) in enumerate(rows):
        y = 24 + r * (bh + gap); tot = sum(d.get(k, 0) for k in keys) or 1; x = label_w
        out.append(f'<text x="{label_w-8}" y="{y+13}" font-size="10" text-anchor="end">{E(lab)}</text>')
        for k, c in zip(keys, colors):
            n = d.get(k, 0)
            if not n: continue
            w = plot * n / tot
            out.append(f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="{bh}" fill="{c}"/>')
            if w > 18: out.append(f'<text x="{x+w/2:.1f}" y="{y+12.5}" font-size="8.8" font-weight="700" fill="#fff" text-anchor="middle">{n}</text>')
            x += w
        out.append(f'<text x="{x+5:.1f}" y="{y+13}" font-size="9" fill="{GREY}">{tot}</text>')
    out.append('</svg>')
    return ''.join(out)

class Diagram:
    def __init__(self, w, h):
        self.w, self.h, self.parts = w, h, []
    def box(self, x, y, w, h, lines, fill=NAVY, color='#fff', size=10, bold_first=True, stroke=None, rx=4, dash=False):
        st = f' stroke="{stroke}" stroke-width="1.2"' + (' stroke-dasharray="4 3"' if dash else '') if stroke else ''
        self.parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}"{st}/>')
        if isinstance(lines, str): lines = [lines]
        n = len(lines); lh = size * 1.22
        y0 = y + h / 2 - (n - 1) * lh / 2 + size * 0.35
        for i, t in enumerate(lines):
            fw = '700' if (i == 0 and bold_first) else '400'
            fs = size if i == 0 else size * 0.86
            self.parts.append(f'<text x="{x+w/2}" y="{y0+i*lh:.1f}" font-size="{fs:.1f}" font-weight="{fw}" fill="{color}" text-anchor="middle">{E(t)}</text>')
        return (x, y, w, h)
    def line(self, x1, y1, x2, y2, color=GREY, dash=False, width=1.3, arrow=False):
        d = ' stroke-dasharray="5 3"' if dash else ''
        m = ' marker-end="url(#arr)"' if arrow else ''
        self.parts.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{width}"{d}{m}/>')
    def elbow(self, a, b, color=GREY, dash=False, arrow=False):
        """connect bottom-centre of box a to top-centre of box b with an elbow."""
        x1 = a[0] + a[2] / 2; y1 = a[1] + a[3]; x2 = b[0] + b[2] / 2; y2 = b[1]; ym = (y1 + y2) / 2
        d = ' stroke-dasharray="5 3"' if dash else ''
        m = ' marker-end="url(#arr)"' if arrow else ''
        self.parts.append(f'<path d="M{x1},{y1} V{ym} H{x2} V{y2}" fill="none" stroke="{color}" stroke-width="1.3"{d}{m}/>')
    def text(self, x, y, t, size=9, color=GREY, anchor='middle', weight='400', italic=False):
        it = ' font-style="italic"' if italic else ''
        self.parts.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" text-anchor="{anchor}" font-weight="{weight}"{it}>{E(t)}</text>')
    def svg(self):
        defs = f'<defs><marker id="arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{GREY}"/></marker></defs>'
        return f'<svg viewBox="0 0 {self.w} {self.h}" xmlns="http://www.w3.org/2000/svg" {FONT}>{defs}{"".join(self.parts)}</svg>'
