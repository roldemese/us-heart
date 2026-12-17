#!/usr/bin/env python3
"""Print the text of a U.S. Code section from the local release-point XML copy. usage: usc_text.py 10 8013"""
import re, sys, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def section(title, sec):
    p = os.path.join(ROOT, '..', 'us_code', 'xml', f'usc{int(title):02d}.xml')
    x = open(p, encoding='utf8').read()
    m = re.search(r'<section [^>]*identifier="/us/usc/t%s/s%s"[^>]*>(.*?)</section>' % (title, re.escape(sec)), x, re.S)
    if not m: return None
    t = re.sub(r'<[^>]+>', ' ', m.group(1)); t = re.sub(r'&[a-z]+;', ' ', t)
    return re.sub(r'\s+', ' ', t).strip()
if __name__ == '__main__':
    for s in sys.argv[2:]:
        print(f'--- {sys.argv[1]} USC {s}'); print((section(sys.argv[1], s) or 'NOT FOUND')[:int(os.environ.get("N","1800"))])
