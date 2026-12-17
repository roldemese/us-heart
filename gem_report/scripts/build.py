import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import common
from data import D
import c_front, c_civ, c_mil, c_join, c_howto

CSS = open(os.path.join(HERE, 'style.css')).read()
body_parts = [None, None]
hw = c_howto.howto()
g = c_front.glance(D)
civ = c_civ.html(D); mil = c_mil.html(D); join = c_join.html(D)
toc = c_front.toc_html()
body = f'<!DOCTYPE html><html><head><meta charset="utf-8"><title>{TITLE}</title><style>{CSS}</style></head><body>{toc}{hw}{g}{civ}{mil}{join}</body></html>'
open(os.path.join(ROOT, 'body.html'), 'w').write(body)
json.dump([[k, l, t] for k, l, t, s, v in TOC], open(os.path.join(ROOT, 'raw', 'toc_keys.json'), 'w'))
cover = open(os.path.join(HERE, 'cover.html')).read()
# The source sits in scripts/, so its image path is ../img/. The printed copy sits beside img/.
cover = cover.replace('src="../img/', 'src="img/')
open(os.path.join(ROOT, 'cover.html'), 'w').write(cover)
print('ok', len(body))
