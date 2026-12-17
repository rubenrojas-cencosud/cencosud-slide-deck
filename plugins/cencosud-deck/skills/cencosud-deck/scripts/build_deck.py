#!/usr/bin/env python3
"""Build a Cencosud corporate deck from a JSON spec.
usage: python build_deck.py spec.json out.pptx [--only id1,id2] [--force]
Exit code 2 when lint finds errors (deck is still written with --force)."""
import json, sys, os, argparse, importlib.util
_missing = [m for m in ('pptx', 'PIL', 'cairosvg', 'yaml') if importlib.util.find_spec(m) is None]
if _missing:
    sys.exit('missing python packages: ' + ' '.join(_missing) + '\n  pip install python-pptx pillow cairosvg pyyaml --break-system-packages')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from deckkit.core import P, K, jload, LINT
from deckkit import layouts as Lay
from pptx import Presentation

class Ctx:
    def __init__(self, prs, spec):
        self.prs = prs; self.lang = spec.get('lang')
        brands = jload('config', 'brands.json')
        self.brand = brands.get(spec.get('brand') or jload('config', 'settings.json').get('default_brand', 'cencosud'))
        if self.brand is None: LINT.err('deck', f'unknown brand {spec.get("brand")}; see assets/brands.json'); self.brand = brands['cencosud']
        self.lang = self.lang or self.brand.get('lang', 'es')
        from deckkit import core as _c; _c.CURRENT_BRAND.clear(); _c.CURRENT_BRAND.update(self.brand); _c.CURRENT_BRAND['cross'] = spec.get('cross_brands', [])
        if self.lang not in ('es', 'en', 'pt'): LINT.err('deck', 'lang must be es|en|pt')
        self.chap = 0; self.k = 0; self.where = ''
    def new_chapter(self): self.chap += 1; self.k = 0; return self.chap
    def next_number(self): self.k += 1; return f'{max(1, self.chap)}.{self.k}'

def build(spec, out, only=None):
    prs = Presentation(K('master', 'master.pptx'))
    n_master = len(prs.slides)
    ctx = Ctx(prs, spec)
    for i, sl in enumerate(spec['slides'], 1):
        t = sl.get('type'); sid = sl.get('id', f's{i:02d}')
        ctx.where = f'slide {i} ({sid}:{t})'
        fn = Lay.REGISTRY.get(t)
        if not fn: LINT.err(ctx.where, f'unknown type "{t}". Types: {", ".join(Lay.REGISTRY)}'); continue
        if t == 'chapter' and only and sid not in only: ctx.new_chapter(); continue
        if only and sid not in only:
            if t in Lay.INTERIOR and not sl.get('number'): ctx.next_number()
            continue
        s = fn(ctx, sl)
        s._element.cSld.set('name', sid)
        if sl.get('notes'): s.notes_slide.notes_text_frame.text = sl['notes']
    # drop the master's template slides (always the first n_master)
    lst = prs.slides._sldIdLst
    for sldId in list(lst)[:n_master]:
        prs.part.drop_rel(sldId.rId); lst.remove(sldId)
    prs.save(out)
    return out

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('spec'); ap.add_argument('out')
    ap.add_argument('--only'); ap.add_argument('--force', action='store_true')
    a = ap.parse_args()
    spec = json.load(open(a.spec, encoding='utf-8'))
    build(spec, a.out, set(a.only.split(',')) if a.only else None)
    print(LINT.report())
    print('saved', a.out)
    sys.exit(2 if LINT.errors and not a.force else 0)
