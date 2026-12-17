"""Proof every page: not blank, nothing outside the page box, footer number = PDF page, contents numbers land on their headings."""
import subprocess, re, json, sys, os
pdf = 'us_heart_gem_report.pdf'
n = int(re.search(r"Pages:\s+(\d+)", subprocess.run(["pdfinfo", pdf], capture_output=True, text=True).stdout).group(1))
bad = []
xml = subprocess.run(["pdftotext", "-bbox", pdf, "-"], capture_output=True, text=True).stdout
pages = re.findall(r'<page width="([\d.]+)" height="([\d.]+)">(.*?)</page>', xml, re.S)
for i, (w, h, body) in enumerate(pages, 1):
    w, h = float(w), float(h)
    words = re.findall(r'xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">([^<]*)<', body)
    if len(words) < 8: bad.append((i, f'only {len(words)} words'))
    for x0, y0, x1, y1, t in words:
        if float(x0) < 0 or float(y0) < 0 or float(x1) > w + 0.5 or float(y1) > h + 0.5: bad.append((i, 'outside page: ' + t)); break
    txt = subprocess.run(["pdftotext", "-f", str(i), "-l", str(i), "-layout", pdf, "-"], capture_output=True, text=True).stdout.rstrip().splitlines()
    if i > 1 and txt and 'The Living Oak' in txt[-1]:
        num = re.search(r'The Living Oak\s+(\d+)\s', txt[-1])
        if not num or int(num.group(1)) != i: bad.append((i, 'footer mismatch: ' + txt[-1].strip()))
# contents page entries
toc = subprocess.run(["pdftotext", "-f", "2", "-l", "2", "-layout", pdf, "-"], capture_output=True, text=True).stdout
keys = json.load(open('raw/toc_keys.json')); tp = json.load(open('raw/toc_pages.json'))
for k, lab, title in keys:
    p = tp[k]; t = subprocess.run(["pdftotext", "-f", str(p), "-l", str(p), pdf, "-"], capture_output=True, text=True).stdout
    if title[:20].upper() not in re.sub(r'\s+', ' ', t).upper() and title[:20] not in re.sub(r'\s+', ' ', t): bad.append((p, f'contents entry {title} not on page'))
    tline = [l for l in toc.splitlines() if title[:15].replace(' ', '').upper() in l.replace(' ', '').upper()]
    if not tline or not re.search(r'\s' + str(p) + r'\s*$', tline[0]): bad.append((2, f'contents line for {title} lacks {p}'))
print('pages', n, 'problems:', bad if bad else 'none')
