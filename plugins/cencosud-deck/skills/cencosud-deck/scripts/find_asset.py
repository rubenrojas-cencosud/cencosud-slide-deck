#!/usr/bin/env python3
"""Find icons / photos / units by keyword (es/en/pt).
usage: python find_asset.py carrito [--kind icon|photo|unit] [--brand tfm]   (--brand searches assets/brand-assets/<brand>/index.json)"""
import json, os, sys, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from deckkit.kit import require_kit
ROOT = require_kit()
def n(s): return unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()
q = n(' '.join(a for a in sys.argv[1:] if not a.startswith('--')))
kind = sys.argv[sys.argv.index('--kind') + 1] if '--kind' in sys.argv else 'icon'
if kind == 'icon':
    idx = json.load(open(os.path.join(ROOT, 'assets', 'icons.json'), encoding='utf-8'))['icons']
    hits = [(k, v['label'], v['keywords']) for k, v in idx.items() if '@circle' not in k and any(t in n(k + ' ' + v['label'] + ' ' + v['keywords']) for t in q.split())]
    for h in hits[:25]: print(f'{h[0]:28} {h[1]:24} {h[2]}')
    if not hits: print('no match: browse assets/icons.json (general, negocio-*)')
elif kind == 'photo' and os.path.isdir(os.path.join(ROOT, 'assets', 'brand-assets')) and '--brand' in sys.argv:
    b = sys.argv[sys.argv.index('--brand') + 1]
    idx = json.load(open(os.path.join(ROOT, 'assets', 'brand-assets', b, 'index.json'), encoding='utf-8'))['assets']
    terms = [t for t in q.split() if t != n(b)]
    hits = [(k, v) for k, v in idx.items() if not terms or any(t in n(k + ' ' + v['category'] + ' ' + v['keywords']) for t in terms)]
    for k, v in hits[:40]: print(f"{k:48} {v['category']:20} {v['aspect']:>5} {'cutout' if v['cutout'] else ''}")
    if not hits: print('no match; categories:', sorted({v['category'] for v in idx.values()}))
else:
    folder = {'photo': 'photos', 'unit': 'units'}[kind]
    for f in sorted(os.listdir(os.path.join(ROOT, 'assets', folder))):
        if not q or any(t in n(f) for t in q.split()): print(f.rsplit('.', 1)[0])
