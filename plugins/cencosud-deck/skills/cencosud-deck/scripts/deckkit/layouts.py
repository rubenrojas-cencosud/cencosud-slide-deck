"""deckkit.layouts — one function per slide type. Each type has its rules in slides/<type>.md
(frontmatter = numeric limits read here; body = usage rules for Claude). Keep them in sync:
change a limit in the .md, not in code."""
import math, os, re, yaml
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION, XL_LABEL_POSITION
from pptx.util import Pt
from .core import *
from .core import _runs

def rules(t):
    fp = P('slides', f'{t}.md')
    s = open(fp, encoding='utf-8').read()
    m = re.match(r'^---\n(.*?)\n---', s, re.S)
    return yaml.safe_load(m.group(1)) if m else {}

def L(ctx, key): return I18N['labels'][key][ctx.lang]

def check_count(t, n, where):
    r = rules(t); lo, hi = r.get('min_items', 1), r.get('max_items', 99)
    if n < lo or n > hi:
        alt = r.get('if_more', '')
        LINT.err(where, f'{t} takes {lo}–{hi} items, got {n}. {alt}')
    return r

# ---------- common chrome ----------
def seal(ctx, slide, kind):
    g = GRID['seal'][kind]; lang = ctx.lang
    f = 'mark' if g['kind'] == 'mark' else 'somos-cencosud'
    path = K('assets', 'seals', f'{f}-{lang}-{g["tone"]}.svg')
    if 'cx' in g:
        pic = svg_picture(slide, path, 0, 0, h=g['h'], nm='brand.seal')
        pic.left = E(g['cx'] - pic.width / 12700 / 2); pic.top = E(g['cy'] - g['h'] / 2)
    elif g.get('anchor') == 'right':
        pic = svg_picture(slide, path, 0, g['y'], h=g['h'], nm='brand.seal')
        pic.left = E(g['right'] - pic.width / 12700)
    else:
        svg_picture(slide, path, g['x'], g['y'], h=g['h'], nm='brand.seal')

def header(ctx, slide, spec):
    h = GRID['header']
    num = spec.get('number') or ctx.next_number()
    n = h['number']
    text(slide, n['x'], n['y'], n['w'], n['h'], num, n['style'], n['color'], align='r', anchor='t', nm='hdr.number', fit=False, inset=False, wrap=False, weight=n.get('weight', 700))
    vline(slide, h['rule']['x'], h['rule']['y'], h['rule']['h'], h['rule']['color'], nm='hdr.rule')
    t = h['title']
    title = spec.get('title', '')
    if not title: LINT.err(ctx.where, 'interior slide without title')
    text(slide, t['x'], t['y'], t['w'], t['h'], title, t['style'], t['color'], nm='hdr.title', where=ctx.where + ' title', max_lines=1, inset=False, wrap=False)
    if spec.get('subtitle'):
        s = h['subtitle']; text(slide, s['x'], s['y'], s['w'], s['h'], spec['subtitle'], s['style'], s['color'], nm='hdr.subtitle', where=ctx.where, inset=False)
    if spec.get('flag'):
        fp = K('assets', 'flags', f'{spec["flag"]}.png')
        if os.path.exists(fp): picture(slide, fp, 846, 22, 24, 24, nm='hdr.flag')
    seal(ctx, slide, 'interior')

def interior(ctx, spec, bg=None):
    s = ctx.prs.slides.add_slide(layout(ctx.prs, 'Diapositiva de título'))
    for ph in list(s.placeholders): ph._element.getparent().remove(ph._element)
    if bg: rect(s, 0, 0, 960, 540, bg, nm='bg')
    header(ctx, s, spec)
    return s

C = GRID['content']
def content_box(spec, photo=False):
    x, y, w, h = C['x'], C['y'] + (14 if spec.get('subtitle') else 0), C['w'], C['h'] - (14 if spec.get('subtitle') else 0)
    if photo:
        pw = GRID['photo_col']['w']; return (x, y, w - pw - GRID['photo_col']['gap'], h), (x + w - pw, y, pw, h)
    return (x, y, w, h), None

def place_photo(s, ph, box, nm='photo'):
    fp = photo_path(ph)
    if fp: picture(s, fp, *box, nm=nm, mode='contain')

# ---------- fixed-art slides (cloned from master) ----------
COVER = {  # title grows UPWARD from a fixed baseline; date and marks keep a fixed margin to the panel edge
    'photo':   {'title': (64, 96, 330, 222), 'date': (65, 324, 330, 26), 'marks': (65, 362, 30)},
    'compose': {'title': (64, 96, 330, 222), 'date': (65, 324, 330, 26), 'marks': (65, 362, 30)},
    'simple':  {'title': (149, 112, 516, 168), 'date': (150, 286, 330, 26), 'marks': (150, 322, 30)},
}
COMPOSE_SLOTS = [  # measured from the corporate cover: big top, small top-right, bottom-right (bleeds)
    {'box': (238, 0, 462, 362), 'flip': False},
    {'box': (732, 24, 206, 210), 'flip': True},
    {'box': (566, 270, 394, 270), 'flip': False},
]
def cover(ctx, spec):
    v = spec.get('variant') or ('compose' if ctx.brand.get('cover_photos') else 'photo')
    base = 'simple' if v == 'simple' else 'photo'
    s = clone_slide(ctx.prs, master_slide(ctx.prs, f'cover-{base}'))
    g = COVER[v]
    if v == 'compose':
        photos = spec.get('photos') or ctx.brand.get('cover_photos') or []
        if len(photos) < 3: LINT.err(ctx.where, 'compose cover needs 3 photos (spec.photos or brand.cover_photos)')
        bg = [sh for sh in s.shapes if sh.shape_type == 13 and sh.width / 12700 > 900]
        for sh in bg: sh._element.getparent().remove(sh._element)          # drop the baked collage
        panel = [sh for sh in s.shapes if sh.shape_type == 13 and 400 < sh.width / 12700 < 600][0]
        for i, (ph, slot) in enumerate(zip(photos[:3], COMPOSE_SLOTS)):
            fp = photo_path(ph)
            if not fp: continue
            pic = masked_photo(s, fp, *slot['box'], nm=f'cover.photo{i+1}', flip=slot['flip'])
            panel._element.addprevious(pic._element)                         # photos behind the panel
        # tricolor bar on top of the photos (measured from the corporate cover: 338–564 blue, 564–593 light blue, 593–622 orange, y 531, 9pt)
        for sh in [sh for sh in s.shapes if sh.shape_type == 13 and sh.top / 12700 > 520 and sh.height / 12700 < 12]:
            sh._element.getparent().remove(sh._element)
        for bx, bw, col in ((338, 226, 'blue-500'), (564, 29, 'blue-300'), (593, 29, 'orange')):
            rect(s, bx, 531, bw, 9, col, nm='cover.bar')
    t = find(s, 'slot.title'); tx, ty, tw, th = g['title']
    t.left, t.top, t.width, t.height = E(tx), E(ty), E(tw), E(th)
    t.text_frame.vertical_anchor = MSO_ANCHOR.BOTTOM
    sz = fit_size(spec.get('title', ''), 'title-cover', tw, th, ctx.where + ' title', max_lines=5)
    set_slot_text(t, spec.get('title', ''), size=sz)
    d = spec.get('date') or spec.get('subtitle') or ''
    dt = find(s, 'slot.date')
    if d:
        set_slot_text(dt, d); dx, dy, dw, dh = g['date']; dt.left, dt.top, dt.width, dt.height = E(dx), E(dy), E(dw), E(dh)
    else: dt._element.getparent().remove(dt._element)
    seal(ctx, s, f'cover-{base}')
    marks = []   # (path, height): unit logos are circles with padding -> drawn larger to match visual weight
    if ctx.brand.get('product_logo'): marks.append((K('assets', 'logos', ctx.brand['product_logo'] + '.png'), 30))
    if ctx.brand.get('unit'): marks.append((K('assets', 'units', ctx.brand['unit'] + '.png'), 44))
    mx, my, mh = g['marks']
    for m, hh in marks:
        if os.path.exists(m):
            pic = picture(s, m, mx, my + (mh - hh) / 2 if hh < mh else my, h=hh, nm='brand.mark'); mx += pic.width / 12700 + 12
    return s

def chapter(ctx, spec):
    n = ctx.new_chapter()
    R = rules('chapter')
    locked = {int(k): v for k, v in R.get('brand_variants', {}).items()}   # variant -> brand family
    fam = ctx.brand.get('family')
    own = [v for v, f in locked.items() if f == fam]
    seq = own + R.get('default_sequence', list(range(1, 12)))               # a brand opens with its own cover
    var = spec.get('variant') or seq[(n - 1) % len(seq)]
    if var in locked and locked[var] != fam:
        LINT.err(ctx.where, f'chapter variant {var} is exclusive to {locked[var]} (brand assets); this deck is "{ctx.brand.get("name")}". Use one of {R.get("default_sequence")}')
    s = clone_slide(ctx.prs, master_slide(ctx.prs, f'chapter-{var:02d}'))
    # Brand photos: a banner with `chapter_photos` (brands.json) swaps the corporate photo of the cover for its own.
    ph = spec.get('photo') or (ctx.brand.get('chapter_photos') or [None])[(n - 1) % max(1, len(ctx.brand.get('chapter_photos') or [1]))]
    if ph:
        if var not in R.get('photo_variants', []):
            LINT.warn(ctx.where, f'chapter variant {var} cannot take a brand photo (supported: {R.get("photo_variants")}); keeping the corporate photo')
        else:
            fp = photo_path(ph)
            old = [sh for sh in s.shapes if sh.shape_type == 13 and sh.left / 12700 >= 400 and sh.width / 12700 >= 400 and sh.height / 12700 >= 500]
            if fp and old:
                o = old[0]; box = [v / 12700 for v in (o.left, o.top, o.width, o.height)]
                pic = picture(s, fp, *box, nm='chapter.photo', mode='cover')
                o._element.addprevious(pic._element); o._element.getparent().remove(o._element)   # same z-order, behind the color shape
    num = find(s, 'slot.number')
    set_slot_text(num, spec.get('number') or f'{n:02d}')
    # never wraps; left-aligned with the title box so both texts start on the same x
    tt_box = find(s, 'slot.title')
    num.text_frame.word_wrap = False; num.left = tt_box.left; num.width = E(260)
    for p_ in num.text_frame.paragraphs: p_.alignment = ALIGN['l']
    numtxt = spec.get('number') or f'{n:02d}'
    run0 = num.text_frame.paragraphs[0].runs[0]
    nsz = run0.font.size.pt if run0.font.size else 88
    x0 = num.left / 12700 + num.text_frame.margin_left / 12700
    rule = find(s, 'slot.rule')
    if rule is not None:
        rule.left = E(x0); rule.width = E(text_w(numtxt, 700, nsz))
    tt = spec.get('title', '')
    t = find(s, 'slot.title')
    sz = fit_size(tt, 'section-title', t.width / 12700, t.height / 12700, ctx.where + ' title', max_lines=3)
    set_slot_text(t, tt, size=sz)
    seal(ctx, s, 'chapter')
    return s

def agenda(ctx, spec):
    items = spec.get('items', [])
    r = check_count('agenda', len(items), ctx.where)
    s = clone_slide(ctx.prs, master_slide(ctx.prs, 'agenda'))
    set_slot_text(find(s, 'slot.title'), spec.get('title') or L(ctx, 'agenda'))
    n = max(1, len(items)); x0, x1, y = 82, 861, 214
    gap = 32 if n <= 4 else 16
    w = (x1 - x0 - gap * (n - 1)) / n
    for i, it in enumerate(items):
        x = x0 + i * (w + gap)
        text(s, x, y, w, 61, f'{i + 1:02d}', 'agenda-num', 'white', align='c', anchor='b', nm=f'item{i+1}.num', fit=False, wrap=False)
        nw = text_w(f'{i + 1:02d}', 700, TYPE['agenda-num']['size'])
        hline(s, x + w / 2 - nw / 2, y + 77, nw, 'white', nm=f'item{i+1}.rule')
        text(s, x, y + 92, w, 70, it, 'body-lg', 'white', align='c', nm=f'item{i+1}.label', where=f'{ctx.where} item {i+1}')
    seal(ctx, s, 'chapter')
    return s

def closing(ctx, spec):
    s = clone_slide(ctx.prs, master_slide(ctx.prs, 'blank-blue'))
    seal(ctx, s, 'closing')
    msg = spec.get('message')
    if msg: text(s, 180, 340, 600, 50, msg, 'subtitle', 'white', align='c', nm='closing.message', where=ctx.where)
    return s

# ---------- content slides (generated from atoms) ----------
def cards(ctx, spec):
    items = spec.get('items', []); r = check_count('cards', len(items), ctx.where)
    band = spec.get('variant') == 'band'
    s = interior(ctx, spec, bg='panel' if band else None)
    if band: rect(s, 0, 401, 960, 139, 'blue-500', nm='band')
    (x, y, w, h), pbox = content_box(spec, photo=bool(spec.get('photo')))
    if pbox and spec.get('note'): pbox = (pbox[0], pbox[1], pbox[2], pbox[3] - 96)
    n = max(1, len(items)); gap = GRID['card_gap']
    cw = (w - gap * (n - 1)) / n
    if cw < r.get('min_card_w', 150): LINT.err(ctx.where, f'cards too narrow ({cw:.0f}pt). {r.get("if_more","")}')
    for i, it in enumerate(items):
        cx = x + i * (cw + gap); p = f'card{i+1}'
        rect(s, cx, y, cw, h, 'white' if band else 'panel', radius=TOK['radius']['xl'], nm=p + '.bg')
        d = 62; icon_disc(s, it.get('icon'), cx + cw / 2 - d / 2, y + 24, d, nm=p + '.icon')
        if not it.get('icon'): LINT.warn(ctx.where, f'{p} without icon')
        text(s, cx + 12, y + 98, cw - 24, 56, it.get('head', ''), 'body-lg', 'text', align='c', anchor='m', nm=p + '.head', where=f'{ctx.where} {p} head', max_lines=2, weight=700)
        hline(s, cx + 12, y + 160, cw - 24, 'line', nm=p + '.rule')
        text(s, cx + 14, y + 172, cw - 28, h - 172 - 20, it.get('body', ''), 'body', 'text', nm=p + '.body', where=f'{ctx.where} {p} body')
    if pbox: place_photo(s, spec['photo'], pbox)
    if spec.get('note') and pbox:
        ellipse(s, pbox[0], pbox[1] + pbox[3] + 16, 18, 'panel', nm='note.dot')
        text(s, pbox[0] + 24, pbox[1] + pbox[3] + 8, pbox[2] - 24, 88, spec['note'], 'caption', 'text', nm='note', where=ctx.where + ' note')
    return s

def icon_list(ctx, spec):
    items = spec.get('items', []); r = check_count('icon-list', len(items), ctx.where)
    s = interior(ctx, spec)
    (x, y, w, h), _ = content_box(spec)
    intro = spec.get('intro')
    if intro or spec.get('photo'):
        iw = 220
        if intro:
            text(s, x, y + 6, iw, 46, intro.get('head', ''), 'body-lg', 'text', nm='intro.head', where=ctx.where, max_lines=2)
            text(s, x, y + 56, iw, 120, intro.get('body', ''), 'body-sm', 'text', nm='intro.body', where=ctx.where)
        if spec.get('photo'): place_photo(s, spec['photo'], (0, 300, 220, 240))
        x, w = x + iw + 24, w - iw - 24
    n = len(items); cols = 1 if n <= r.get('one_col_max', 4) else 2
    rows = math.ceil(n / cols); gap = 14
    rh = min(83, (h - gap * (rows - 1)) / rows); cw = (w - 24 * (cols - 1)) / cols
    for i, it in enumerate(items):
        c, rr = (i // rows, i % rows); cx = x + c * (cw + 24); cy = y + rr * (rh + gap); p = f'item{i+1}'
        rect(s, cx, cy, cw, rh, 'panel', radius=rh * 0.38, nm=p + '.bg')
        d = min(57, rh - 18); icon_disc(s, it.get('icon'), cx + 16, cy + (rh - d) / 2, d, nm=p + '.icon')
        tx = cx + 16 + d + 14; tw = cw - (tx - cx) - 16
        if it.get('body'):
            text(s, tx, cy + 6, tw, rh * 0.45, it.get('head', ''), 'body-lg', 'text', anchor='b', nm=p + '.head', where=f'{ctx.where} {p}', max_lines=1, weight=700)
            text(s, tx, cy + rh * 0.5, tw, rh * 0.48 - 4, it['body'], 'caption', 'text', nm=p + '.body', where=f'{ctx.where} {p}')
        else:
            text(s, tx, cy, tw, rh, it.get('head', ''), 'body-lg', 'text', anchor='m', nm=p + '.head', where=f'{ctx.where} {p}', max_lines=2, weight=700)
    return s

def status_chip(ctx, s, x, y, key, w=92, h=18, nm='chip'):
    if key not in I18N['status_color']:
        LINT.err(ctx.where, f'unknown status "{key}" (use {", ".join(I18N["status_color"])})'); return
    col = I18N['status_color'][key]; ink = 'ink' if col == 'status-warn' else 'white'
    rect(s, x, y, w, h, col, radius=h / 2, nm=nm + '.bg')
    text(s, x, y, w, h, L(ctx, key), 'label', ink, align='c', anchor='m', nm=nm + '.label', fit=False, inset=False)

def numbered(ctx, spec):
    items = spec.get('items', []); r = check_count('numbered', len(items), ctx.where)
    s = interior(ctx, spec)
    (x, y, w, h), pbox = content_box(spec, photo=bool(spec.get('photo')))
    if spec.get('pill'):
        rect(s, x, y + 6, min(330, w), 36, 'mint', radius=18, nm='pill.bg')
        text(s, x, y + 6, min(330, w), 36, spec['pill'], 'body', 'white', align='c', anchor='m', nm='pill.text', fit=False)
        for r_ in s.shapes[-1].text_frame.paragraphs[0].runs: r_.font.name = FONT_FACE[600]
        y, h = y + 60, h - 60
    n = max(1, len(items)); ih = min(h / n, rules('numbered').get('max_item_h', 96))
    for i, it in enumerate(items):
        it = it if isinstance(it, dict) else {'text': it}
        cy = y + i * ih; p = f'item{i+1}'
        text(s, x, cy, 60, 40, f'{i+1:02d}', 'list-num', 'blue-600', align='c', anchor='t', nm=p + '.num', fit=False, wrap=False)
        tw = w - 72 - (110 if it.get('status') else 0)
        body = (f"**{it['head']}** " if it.get('head') else '') + it.get('text', '')
        text(s, x + 72, cy, tw, ih - 14, body, 'body', 'text', nm=p + '.text', where=f'{ctx.where} {p}')
        if it.get('status'): status_chip(ctx, s, x + w - 100, cy + 6, it['status'], nm=p + '.status')
        if i < n - 1: hline(s, x + 20, cy + ih - 6, w - 20, 'mint', nm=p + '.rule')
    if pbox: place_photo(s, spec['photo'], pbox)
    return s

def _fmt(ctx, v):
    if isinstance(v, str): return v
    f = I18N['number'][ctx.lang]
    if isinstance(v, float) and v % 1:
        d = min(3, len(repr(v).split('.')[1])); s = f'{v:,.{d}f}'
    else: s = f'{int(v):,}'
    return s.replace(',', '§').replace('.', f['dec']).replace('§', f['thou'])

def _chart(ctx, s, box, ch, nm='chart'):
    kind = ch.get('type', 'column')
    t = {'column': XL_CHART_TYPE.COLUMN_CLUSTERED, 'bar': XL_CHART_TYPE.BAR_CLUSTERED, 'line': XL_CHART_TYPE.LINE_MARKERS,
         'donut': XL_CHART_TYPE.DOUGHNUT, 'stacked': XL_CHART_TYPE.COLUMN_STACKED, 'pie': XL_CHART_TYPE.PIE}[kind]
    series = ch.get('series', [])
    if len(series) > 5: LINT.err(ctx.where, 'more than 5 series in a chart')
    cd = CategoryChartData(); cd.categories = ch.get('categories', [])
    for se in series: cd.add_series(se['name'], se['values'])
    x, y, w, h = box
    gf = s.shapes.add_chart(t, E(x), E(y), E(w), E(h), cd); gf.name = nm
    c = gf.chart; c.font.name = 'Montserrat'; c.font.size = Pt(9); c.font.color.rgb = rgb('slate-500')
    pal = TOK['chart_series']
    if ch.get('title'):
        c.has_title = True; c.chart_title.text_frame.text = ch['title']
        for r_ in c.chart_title.text_frame.paragraphs[0].runs: r_.font.size = Pt(12); r_.font.name = FONT_FACE[600]; r_.font.color.rgb = rgb('text')
    else: c.has_title = False
    if kind in ('donut', 'pie'):
        pl = c.plots[0]
        for i, pt in enumerate(pl.series[0].points):
            pt.format.fill.solid(); pt.format.fill.fore_color.rgb = rgb(pal[i % len(pal)])
        pl.has_data_labels = True; dl = pl.data_labels; dl.number_format = ch.get('format', '0%'); dl.number_format_is_linked = False
        dl.font.size = Pt(9); dl.font.color.rgb = rgb('white')
        c.has_legend = True; c.legend.position = XL_LEGEND_POSITION.BOTTOM; c.legend.include_in_layout = False
    else:
        for i, se in enumerate(c.plots[0].series):
            col = rgb(series[i].get('color', pal[i % len(pal)]))
            if kind == 'line':
                se.format.line.color.rgb = col; se.format.line.width = Pt(2); se.smooth = False
                se.marker.format.fill.solid(); se.marker.format.fill.fore_color.rgb = col; se.marker.format.line.fill.background()
            else:
                se.format.fill.solid(); se.format.fill.fore_color.rgb = col
        if kind != 'line': c.plots[0].gap_width = 60
        c.has_legend = len(series) > 1
        if c.has_legend: c.legend.position = XL_LEGEND_POSITION.BOTTOM; c.legend.include_in_layout = False
        va = c.value_axis; va.has_major_gridlines = True; va.major_gridlines.format.line.color.rgb = rgb('line')
        va.format.line.fill.background(); c.category_axis.format.line.color.rgb = rgb('line')
        if ch.get('labels', True):
            pl = c.plots[0]; pl.has_data_labels = True; pl.data_labels.font.size = Pt(8)
            pl.data_labels.font.color.rgb = rgb('text')
            if ch.get('format'): pl.data_labels.number_format = ch['format']; pl.data_labels.number_format_is_linked = False
    return gf

TILE_ROT = ['slate-500', 'blue-500', 'teal', 'mint', 'navy-800', 'violet', 'blue-600', 'orange']
def kpis(ctx, spec):
    items = spec.get('items', []); r = check_count('kpis', len(items), ctx.where)
    s = interior(ctx, spec)
    (x, y, w, h), _ = content_box(spec)
    side = spec.get('chart')
    if spec.get('lead'):
        text(s, x, y, w if not side else 470, 26, spec['lead'], 'body', 'text', nm='lead', where=ctx.where, max_lines=1); y += 32; h -= 32
    lw = 470 if side else w
    concl = spec.get('conclusion')
    th_area = h - (150 if concl else 0)
    n = max(1, len(items)); cols = min(n, (2 if n <= 4 else 3) if side else 4)
    rows = math.ceil(n / cols); g = 16
    tw = (lw - g * (cols - 1)) / cols
    big = not side and not concl
    th = min(170 if big else 110, (th_area - g * (rows - 1)) / rows)
    if big: y = y + max(0, (th_area - (rows * th + g * (rows - 1))) / 2 - 20)
    vstyle = 'kpi-lg' if big and th >= 140 else 'kpi'
    for i, it in enumerate(items):
        cx = x + (i % cols) * (tw + g); cy = y + (i // cols) * (th + g); p = f'kpi{i+1}'
        col = it.get('color') or TILE_ROT[i % len(TILE_ROT)]
        rect(s, cx, cy, tw, th, col, radius=TOK['radius']['md'], nm=p + '.bg')
        if it.get('icon'):
            ip = icon_path(it['icon'])
            if ip: svg_picture(s, ip, cx + 10, cy + 9, 20, 20, color='white', nm=p + '.icon')
        text(s, cx + 6, cy + th * 0.16, tw - 12, th * 0.42, _fmt(ctx, it.get('value', '')), vstyle, 'white', align='c', anchor='b', nm=p + '.value', where=f'{ctx.where} {p}', max_lines=1)
        text(s, cx + 6, cy + th * 0.58, tw - 12, th * 0.2, it.get('label', ''), 'caption', 'white', align='c', anchor='t', nm=p + '.label', where=f'{ctx.where} {p}', max_lines=1)
        if it.get('delta'):
            up = not str(it['delta']).strip().startswith('-')
            arrow = '▲' if up else '▼'
            text(s, cx + 6, cy + th * 0.76, tw - 12, th * 0.2, f"{arrow} {it['delta']}", 'label', 'white', align='c', anchor='t', nm=p + '.delta', fit=False)
        else: LINT.warn(ctx.where, f'{p}: KPI without variation vs previous period')
    if concl:
        cy = y + h - 140
        rect(s, x, cy, lw, 140, 'blue-600', radius=TOK['radius']['lg'], nm='conclusion.bg')
        ip = icon_path(concl.get('icon', 'informe'))
        if ip: svg_picture(s, ip, x + 18, cy + 16, 20, 20, color='white', nm='conclusion.icon')
        text(s, x + 44, cy + 12, lw - 60, 28, concl.get('head') or L(ctx, 'conclusion'), 'body-lg', 'white', nm='conclusion.head', where=ctx.where, max_lines=1, weight=700)
        text(s, x + 18, cy + 44, lw - 36, 88, concl.get('body', ''), 'body-sm', 'white', nm='conclusion.body', where=ctx.where + ' conclusion')
    if side:
        bx = (x + lw + 24, y, w - lw - 24, h)
        rect(s, *bx, 'panel', radius=TOK['radius']['lg'], nm='chart.bg')
        _chart(ctx, s, (bx[0] + 12, bx[1] + 12, bx[2] - 24, bx[3] - 24), side)
    return s

def chart(ctx, spec):
    s = interior(ctx, spec)
    (x, y, w, h), _ = content_box(spec)
    ins = spec.get('insights', [])
    if len(ins) > rules('chart').get('max_insights', 4): LINT.err(ctx.where, 'too many insights')
    if spec.get('source'): h -= 18; text(s, x, y + h + 2, w, 16, spec['source'], 'caption', 'muted', nm='source', fit=False, inset=False)
    cw = w - (320 if ins else 0)
    rect(s, x, y, cw, h, 'panel', radius=TOK['radius']['lg'], nm='chart.bg')
    _chart(ctx, s, (x + 14, y + 14, cw - 28, h - 28), spec.get('chart', {}))
    if ins:
        ix = x + cw + 24; iw = w - cw - 24; ih = h / len(ins)
        for i, t in enumerate(ins):
            cy = y + i * ih
            text(s, ix, cy, 44, 34, f'{i+1:02d}', 'list-num', 'blue-600', nm=f'insight{i+1}.num', fit=False, wrap=False)
            text(s, ix + 48, cy, iw - 48, ih - 10, t, 'body-sm', 'text', nm=f'insight{i+1}.text', where=f'{ctx.where} insight {i+1}')
            if i < len(ins) - 1: hline(s, ix, cy + ih - 6, iw, 'line')
    return s

def text_photo(ctx, spec):
    s = interior(ctx, spec)
    (x, y, w, h), pbox = content_box(spec, photo=bool(spec.get('photo')))
    if spec.get('lead'):
        text(s, x, y + 10, w, 60, spec['lead'], 'subtitle', 'blue-600', nm='lead', where=ctx.where, max_lines=2); y += 76; h -= 76
    text(s, x, y + 10, w, h - 10, spec.get('body', ''), 'body', 'text', nm='body', where=ctx.where + ' body')
    if pbox: place_photo(s, spec['photo'], pbox)
    return s

def callout(ctx, spec):
    s = interior(ctx, spec)
    x, y, w, h = 48, 120, 864, 330
    from pptx.enum.shapes import MSO_SHAPE as M
    rect(s, x, y, w, h, 'panel', shape=M.ROUND_2_DIAG_RECTANGLE, nm='callout.bg')
    pw = 0
    if spec.get('photo'): pw = 290; place_photo(s, spec['photo'], (x + w - pw, y, pw, h))
    icon_disc(s, spec.get('icon', 'informacion'), x + 36, y + 26, 54, nm='callout.icon')
    text(s, x + 104, y + 26, w - pw - 140, 54, spec.get('head', ''), 'subtitle', 'text', anchor='m', nm='callout.head', where=ctx.where, max_lines=2, weight=700)
    text(s, x + 36, y + 100, w - pw - 72, h - 124, spec.get('body', ''), 'body', 'text', nm='callout.body', where=ctx.where + ' body')
    return s

def timeline(ctx, spec):
    items = spec.get('items', []); check_count('timeline', len(items), ctx.where)
    s = interior(ctx, spec)
    x, w = 56, 848; n = max(1, len(items)); sw = w / n; ay = 304
    rot = ['blue-500', 'mint', 'blue-600', 'teal', 'violet', 'sky', 'navy-700']
    for i, it in enumerate(items):
        sx = x + i * sw; p = f'm{i+1}'
        rect(s, sx, ay, sw, 13, it.get('color') or rot[i % len(rot)], nm=p + '.bar')
        text(s, sx, ay - 30, sw, 26, it.get('label', ''), 'body-lg', 'text', align='l', anchor='b', nm=p + '.label', fit=False)
        up = i % 2 == 1
        if up:
            vline(s, sx + 18, ay - 52, 22, 'slate-500', nm=p + '.tick')
            text(s, sx + 6, ay - 140, sw - 4, 86, it.get('text', ''), 'body-sm', 'text', anchor='b', nm=p + '.text', where=f'{ctx.where} {p}')
        else:
            vline(s, sx + 18, ay + 13, 44, 'slate-500', nm=p + '.tick')
            text(s, sx + 6, ay + 62, sw - 4, 96, it.get('text', ''), 'body-sm', 'text', nm=p + '.text', where=f'{ctx.where} {p}')
    if spec.get('highlight'):
        hl = spec['highlight']
        rect(s, 600, 86, 312, 70, 'panel', radius=35, nm='highlight.bg')
        icon_disc(s, hl.get('icon', 'calendario'), 612, 93, 56, nm='highlight.icon')
        text(s, 678, 90, 224, 62, hl.get('text', ''), 'caption', 'text', anchor='m', nm='highlight.text', where=ctx.where)
    return s

PAD = 12 + 4  # cell margins L+R (6+6) + safety
def _table_widths(ctx, cols, rows, status_cols, avail):
    """Hard rules: (1) every header fits on ONE line; (2) no single word is ever broken;
    (3) short columns (every cell fits on one line in <= SHORT_MAX pt) are sized to their longest cell;
    (4) long-text columns (descriptions, mitigations) absorb the remaining width and wrap."""
    SHORT_MAX = rules('table').get('short_col_max', 150)
    hw, fixed, minw, weight = [], [], [], []
    for j, c in enumerate(cols):
        cells = [str(rw[j]) if j < len(rw) else '' for rw in rows]
        wt = 600 if j == 0 else 400
        if j in status_cols:
            cells = [L(ctx, v) if v in I18N['status_color'] else v for v in cells]; wt = 600
        head = text_w(c, 600, 11) + PAD
        size = 10 if j in status_cols else 11
        full = max([text_w(v, wt, size) for v in cells] + [0]) + PAD
        word = max([text_w(wd, wt, size) for v in cells for wd in v.split()] + [0]) + PAD
        hw.append(head)
        if full <= SHORT_MAX or j in status_cols:
            fixed.append(True); minw.append(max(head, full)); weight.append(0)
        else:
            fixed.append(False); minw.append(max(head, word)); weight.append(sum(len(v) for v in cells) + len(c))
    spare = avail - sum(minw)
    if spare < 0:
        LINT.err(ctx.where, f'table needs {sum(minw):.0f}pt but only {avail:.0f}pt available: too many columns or headers too long — shorten headers or split the table')
        k = avail / sum(minw); return [m * k for m in minw]
    tot = sum(weight)
    if tot == 0:  # all short columns: spread the spare evenly so the table spans the content width
        return [m + spare / len(minw) for m in minw]
    return [m + (spare * wg / tot if not fx else 0) for m, wg, fx in zip(minw, weight, fixed)]

def table(ctx, spec):
    cols = spec.get('columns', []); rows = spec.get('rows', [])
    r = check_count('table', len(rows), ctx.where)
    s = interior(ctx, spec)
    (x, y, w, h), _ = content_box(spec)
    status_cols = set(spec.get('status_columns', []))
    widths = _table_widths(ctx, cols, rows, status_cols, w)
    hdr = spec.get('header_color', 'blue-600')
    rh = 30; th = rh * (len(rows) + 1)
    gf = s.shapes.add_table(len(rows) + 1, len(cols), E(x), E(y), E(w), E(min(th, h))); gf.name = 'table'
    tb = gf.table
    tbl_pr = tb._tbl.tblPr; tbl_pr.set('bandRow', '0'); tbl_pr.set('firstRow', '0')
    for i, wd in enumerate(widths): tb.columns[i].width = E(wd)
    def cell(c, val, style, color, fill, bold=False, align='l', wrap=True):
        c.fill.solid(); c.fill.fore_color.rgb = rgb(fill)
        tf = c.text_frame; tf.word_wrap = wrap; c.margin_left = c.margin_right = E(6); c.margin_top = c.margin_bottom = E(3)
        tf.text = ''; p = tf.paragraphs[0]; p.alignment = ALIGN[align]
        st = TYPE[style]; _runs(p, str(val), 600 if bold else st['weight'], st['size'], color)
        c.vertical_anchor = MSO_ANCHOR.MIDDLE
    for j, c in enumerate(cols): cell(tb.cell(0, j), c, 'caption', 'white', hdr, bold=True, wrap=False)
    tb.rows[0].height = E(rh)
    total_lines = 0
    for i, rw in enumerate(rows):
        tb.rows[i + 1].height = E(rh)
        mx = 1
        for j in range(len(cols)):
            v = rw[j] if j < len(rw) else ''
            if j in status_cols and v in I18N['status_color']:
                col = I18N['status_color'][v]; cell(tb.cell(i + 1, j), L(ctx, v), 'label', 'ink' if col == 'status-warn' else 'white', col, align='c')
            else:
                cell(tb.cell(i + 1, j), v, 'caption', 'text', 'surface-alt' if i % 2 else 'white', bold=(j == 0))
                mx = max(mx, wrap_lines(str(v), 600 if j == 0 else 400, 11, widths[j] - PAD)[0])
        total_lines += max(1, mx)
    est = rh + sum([max(rh, 6 + 13.2 * 1)] * 0) + total_lines * 13.2 + len(rows) * 10
    if est > h: LINT.err(ctx.where, f'table too tall (~{est:.0f}pt > {h:.0f}pt): split it in two slides or shorten cells')
    return s

def roadmap(ctx, spec):
    periods = spec.get('periods', []); rows = spec.get('rows', [])
    check_count('roadmap', len(rows), ctx.where)
    s = interior(ctx, spec)
    (x, y, w, h), _ = content_box(spec)
    lw = 150; gx = x + lw + 8; gw = w - lw - 8; pw = gw / max(1, len(periods))
    used = []
    for rw in rows:
        for b in rw.get('bars', []):
            if b.get('status') and b['status'] not in used: used.append(b['status'])
    lx = x + w
    for k in reversed(used):
        lx -= 96; status_chip(ctx, s, lx, 64, k, w=90, h=16, nm=f'legend.{k}')
    for i, pr in enumerate(periods):
        rect(s, gx + i * pw + 2, y, pw - 4, 22, 'panel', radius=11, nm=f'period{i+1}.bg')
        text(s, gx + i * pw, y, pw, 22, pr, 'label', 'text', align='c', anchor='m', nm=f'period{i+1}', fit=False, inset=False)
    top = y + 30; n = max(1, len(rows)); rh = min(56, (h - 30) / n)
    for i in range(len(periods) + 1):
        vline(s, gx + i * pw, top, rh * n, 'line', nm=f'grid{i}')
    for i, rw in enumerate(rows):
        cy = top + i * rh; p = f'row{i+1}'
        rect(s, x, cy + 3, lw, rh - 6, rw.get('color', 'navy-800'), radius=TOK['radius']['md'], nm=p + '.label.bg')
        text(s, x + 6, cy + 3, lw - 12, rh - 6, rw.get('label', ''), 'label', 'white', anchor='m', nm=p + '.label', where=f'{ctx.where} {p}', max_lines=3)
        bars = rw.get('bars', []); bh = min(18, (rh - 10) / max(1, len(bars)) - 2)
        for j, b in enumerate(bars):
            bx = gx + b['start'] * pw; bw = max(14, (b['end'] - b['start']) * pw)
            st = b.get('status', 'todo'); col = I18N['status_color'].get(st, 'status-todo')
            by = cy + 5 + j * (bh + 2)
            rect(s, bx + 2, by, bw - 4, bh, col, radius=TOK['radius']['sm'], nm=f'{p}.bar{j+1}')
            if b.get('label'):
                text(s, bx + 4, by, bw - 8, bh, b['label'], 'label', 'ink' if col == 'status-warn' else 'white', anchor='m', nm=f'{p}.bar{j+1}.label', fit=False, inset=False)
                if wrap_lines(b['label'], 600, 10, bw - 8)[0] > 1: LINT.warn(ctx.where, f'{p} bar label "{b["label"]}" longer than its bar')
    if spec.get('today') is not None:
        tx = gx + spec['today'] * pw
        ln = vline(s, tx, top - 6, rh * n + 6, 'status-danger', weight=1.5, nm='today')
        text(s, tx - 30, top + rh * n + 2, 60, 14, L(ctx, 'today'), 'label', 'status-danger', align='c', nm='today.label', fit=False, inset=False)
    return s

def two_column(ctx, spec):
    s = interior(ctx, spec)
    (x, y, w, h), _ = content_box(spec)
    colw = (w - 24) / 2; heads = ['blue-600', 'mint']
    mx = max([sum(wrap_lines(b, 400, 14, colw - 52)[0] for b in c.get('bullets', [])) for c in spec.get('columns', [])] + [1])
    h = min(h, max(200, 100 + mx * 14 * 1.2 * 1.25))
    for i, col in enumerate(spec.get('columns', [])[:2]):
        cx = x + i * (colw + 24); p = f'col{i+1}'
        rect(s, cx, y, colw, h, 'panel', radius=TOK['radius']['lg'], nm=p + '.bg')
        rect(s, cx + 20, y + 18, colw * 0.6, 34, col.get('color', heads[i]), radius=17, nm=p + '.pill')
        text(s, cx + 20, y + 18, colw * 0.6, 34, col.get('head', ''), 'body', 'white', align='c', anchor='m', nm=p + '.head', where=ctx.where, max_lines=1)
        text(s, cx + 20, y + 70, colw - 40, h - 90, [('b', b) for b in col.get('bullets', [])], 'body', 'text', nm=p + '.bullets', where=f'{ctx.where} {p}')
    return s

def custom(ctx, spec):
    """Prototype a NEW slide type from atoms. Every atom needs an explicit box [x,y,w,h] inside the content area."""
    s = interior(ctx, spec)
    for k, a in enumerate(spec.get('atoms', [])):
        bx = a.get('box', [C['x'], C['y'], 200, 100]); kind = a['atom']; nm = a.get('name', f'atom{k+1}')
        if bx[0] < C['x'] - 1 or bx[1] < C['y'] - 1 or bx[0] + bx[2] > C['x'] + C['w'] + 1 or bx[1] + bx[3] > C['bottom'] + 1:
            LINT.err(ctx.where, f'atom {nm} outside the content area')
        if kind == 'text': text(s, *bx, a.get('text', ''), a.get('style', 'body'), a.get('color', 'text'), a.get('align', 'l'), nm=nm, where=ctx.where)
        elif kind == 'panel': rect(s, *bx, a.get('fill', 'panel'), radius=TOK['radius'].get(a.get('radius', 'lg')), nm=nm)
        elif kind == 'icon': icon_disc(s, a.get('icon'), bx[0], bx[1], bx[2], a.get('disc', 'blue-500'), a.get('ink', 'white'), nm=nm)
        elif kind == 'photo': place_photo(s, a.get('photo'), bx, nm=nm)
        elif kind == 'chip': status_chip(ctx, s, bx[0], bx[1], a.get('status'), bx[2], bx[3], nm=nm)
        elif kind == 'chart': _chart(ctx, s, bx, a.get('chart', {}), nm=nm)
        elif kind == 'kpi':
            rect(s, *bx, a.get('fill', 'blue-500'), radius=TOK['radius']['md'], nm=nm + '.bg')
            text(s, bx[0], bx[1] + bx[3] * .15, bx[2], bx[3] * .45, a.get('value', ''), 'kpi', 'white', 'c', 'b', nm=nm + '.value', where=ctx.where)
            text(s, bx[0], bx[1] + bx[3] * .62, bx[2], bx[3] * .3, a.get('label', ''), 'caption', 'white', 'c', nm=nm + '.label', where=ctx.where)
        else: LINT.err(ctx.where, f'unknown atom {kind}')
    return s

REGISTRY = {'cover': cover, 'agenda': agenda, 'chapter': chapter, 'closing': closing, 'cards': cards,
            'icon-list': icon_list, 'numbered': numbered, 'kpis': kpis, 'chart': chart, 'text-photo': text_photo,
            'callout': callout, 'timeline': timeline, 'table': table, 'roadmap': roadmap, 'two-column': two_column,
            'custom': custom}
INTERIOR = {'cards', 'icon-list', 'numbered', 'kpis', 'chart', 'text-photo', 'callout', 'timeline', 'table', 'roadmap', 'two-column', 'custom'}
