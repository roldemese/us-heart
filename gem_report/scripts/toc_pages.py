"""Pass 2: find the printed page of every TOC entry. Printed number = PDF page (cover is page 1, body page k prints k+1)."""
import sys, subprocess, json, re, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
pdf = sys.argv[1]
n = int(re.search(r"Pages:\s+(\d+)", subprocess.run(["pdfinfo", pdf], capture_output=True, text=True).stdout).group(1))
keys = json.load(open(os.path.join(ROOT, 'raw', 'toc_keys.json')))
pages = [subprocess.run(["pdftotext", "-f", str(p), "-l", str(p), pdf, "-"], capture_output=True, text=True).stdout for p in range(1, n + 1)]
norm = lambda s: re.sub(r'\s+', ' ', s).strip()
out = {}
for key, lab, title in keys:
    for i, t in enumerate(pages):
        if i == 0: continue  # contents page
        head = norm(' '.join(t.strip().splitlines()[:8]))
        if (not lab or lab in head) and norm(title)[:24] in head:
            out[key] = i + 2; break
missing = [k for k, l, t in keys if k not in out]
json.dump(out, open(os.path.join(ROOT, 'raw', 'toc_pages.json'), 'w'))
print(out, 'MISSING:', missing)
