"""deckkit.core — atoms of the Cencosud corporate deck system.
Everything is measured in pt on a 960x540 slide. Colors come from tokens.json (DS),
geometry from rules/grid.json. Nothing here is decorative-by-guess: if a value is not
in the tokens or the grid, it does not belong in a slide."""
import copy, io, json, os, re, hashlib
from lxml import etree
from pptx import Presentation
from pptx.util import Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.opc.constants import RELATIONSHIP_TYPE as RT
from pptx.opc.package import Part
from pptx.opc.packuri import PackURI
from PIL import ImageFont

from .kit import SKILL as ROOT, require_kit
KIT = require_kit()
def P(*a): return os.path.join(ROOT, *a)          # skill: config, slides, docs, scripts (text only)
def K(*a): return os.path.join(KIT, *a)           # kit: master, assets, fonts (binaries)
def jload(*a):
    with open(P(*a), encoding='utf-8') as f: return json.load(f)
def kload(*a):
    with open(K(*a), encoding='utf-8') as f: return json.load(f)

TOK = jload('config', 'tokens.json')
GRID = jload('config', 'grid.json')
I18N = jload('config', 'i18n.json')
COLORS = {k: v for k, v in TOK['colors'].items()}
TYPE = TOK['type']
# 600+ is rendered as Montserrat + bold flag: works on every machine with Montserrat installed
# (a separate 'Montserrat SemiBold' family is not always present, and PowerPoint falls back to Regular).
FONT_FACE = {400: 'Montserrat', 500: 'Montserrat Medium', 600: 'Montserrat', 700: 'Montserrat'}
FONT_FILE = {400: 'Montserrat-Regular.ttf', 500: 'Montserrat-Medium.ttf', 600: 'Montserrat-Bold.ttf', 700: 'Montserrat-Bold.ttf'}

class Lint:
    """Collects rule violations while building; build fails on errors unless --force."""
    def __init__(self): self.items = []
    def err(self, where, msg): self.items.append(('ERROR', where, msg))
    def warn(self, where, msg): self.items.append(('WARN', where, msg))
    @property
    def errors(self): return [i for i in self.items if i[0] == 'ERROR']
    def report(self):
        return '\n'.join(f'[{a}] {b}: {c}' for a, b, c in self.items) or 'lint: ok'
LINT = Lint()

def rgb(c):
    """token name or #hex -> RGBColor. Unknown names are an error (no invented colors)."""
    if isinstance(c, RGBColor): return c
    if c in COLORS: c = COLORS[c]
    if not (isinstance(c, str) and re.fullmatch(r'#?[0-9a-fA-F]{6}', c)):
        raise ValueError(f'color "{c}" is not a token')
    return RGBColor.from_string(c.lstrip('#').upper())

def E(v): return Emu(int(round(v * 12700)))

# ---------- text measuring (deterministic autofit) ----------
_fcache = {}
def _font(weight, size):
    k = (weight, round(size * 4))
    if k not in _fcache:
        _fcache[k] = ImageFont.truetype(K('fonts', FONT_FILE.get(weight, FONT_FILE[400])), size=max(1, int(round(size * 4))))
    return _fcache[k]

def strip_md(t): return re.sub(r'\*\*(.+?)\*\*', r'\1', t)

def wrap_lines(text, weight, size, width):
    f = _font(weight, size); n = 0; maxw = 0
    for para in str(text).split('\n'):
        words = strip_md(para).split(' ')
        line = ''
        if not para.strip(): n += 1; continue
        for w in words:
            cand = (line + ' ' + w).strip()
            if f.getlength(cand) / 4 <= width or not line: line = cand
            else:
                n += 1; maxw = max(maxw, f.getlength(line) / 4); line = w
        n += 1; maxw = max(maxw, f.getlength(line) / 4)
    return n, maxw

def text_w(t, weight, size):
    """Width in pt of a single line of text (Montserrat metrics)."""
    return _font(weight, size).getlength(strip_md(str(t))) / 4

def fit_size(text, style, w, h, where='', min_size=None, max_lines=None, weight=None):
    """Largest size <= style size (down to style min) that fits box w x h (pt). Lints if none."""
    st = TYPE[style]; size = st['size']; lo = min_size or st.get('min', size)
    lh = st.get('lh', 1.2); pad = 7.2 * 2  # default inset L+R
    while True:
        lines, _ = wrap_lines(text, weight or st['weight'], size, w - pad)
        fits = lines * size * lh <= h - 7.2 and (max_lines is None or lines <= max_lines)
        if fits or size <= lo:
            if not fits: LINT.err(where, f'text does not fit ({lines} lines at {size}pt in {w:.0f}x{h:.0f}pt): "{strip_md(str(text))[:50]}…" — shorten it or pick a roomier variant')
            elif size < st['size']: LINT.warn(where, f'autofit {st["size"]}→{size}pt')
            return size
        size -= 1

# ---------- shapes ----------
def name(sh, n):
    sh.name = n; return sh

def rect(slide, x, y, w, h, fill=None, radius=None, line=None, shape=None, nm='rect', shadow=False):
    """radius in pt (converted to the preset's adj)."""
    kind = shape or (MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE)
    sh = slide.shapes.add_shape(kind, E(x), E(y), E(w), E(h))
    if radius and kind == MSO_SHAPE.ROUNDED_RECTANGLE:
        sh.adjustments[0] = min(0.5, radius / max(1, min(w, h)))
    if fill: sh.fill.solid(); sh.fill.fore_color.rgb = rgb(fill)
    else: sh.fill.background()
    if line: sh.line.color.rgb = rgb(line); sh.line.width = Pt(1)
    else: sh.line.fill.background()
    if not shadow:
        sp = sh._element.spPr; ef = etree.SubElement(sp, '{http://schemas.openxmlformats.org/drawingml/2006/main}effectLst')
    sh.text_frame.text = ''
    return name(sh, nm)

def ellipse(slide, x, y, d, fill, nm='disc'):
    sh = slide.shapes.add_shape(MSO_SHAPE.OVAL, E(x), E(y), E(d), E(d))
    sh.fill.solid(); sh.fill.fore_color.rgb = rgb(fill); sh.line.fill.background()
    etree.SubElement(sh._element.spPr, '{http://schemas.openxmlformats.org/drawingml/2006/main}effectLst')
    return name(sh, nm)

def hline(slide, x, y, w, color='line', weight=1, nm='rule'):
    c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, E(x), E(y), E(x + w), E(y))
    c.line.color.rgb = rgb(color); c.line.width = Pt(weight); return name(c, nm)

def vline(slide, x, y, h, color='blue-500', weight=1, nm='rule'):
    c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, E(x), E(y), E(x), E(y + h))
    c.line.color.rgb = rgb(color); c.line.width = Pt(weight); return name(c, nm)

ALIGN = {'l': PP_ALIGN.LEFT, 'c': PP_ALIGN.CENTER, 'r': PP_ALIGN.RIGHT}
ANCHOR = {'t': MSO_ANCHOR.TOP, 'm': MSO_ANCHOR.MIDDLE, 'b': MSO_ANCHOR.BOTTOM}

def _runs(p, text, weight, size, color, bold_weight=700):
    parts = re.split(r'(\*\*.+?\*\*)', text)
    for part in parts:
        if not part: continue
        b = part.startswith('**') and part.endswith('**')
        t = part[2:-2] if b else part
        r = p.add_run(); r.text = t
        wgt = bold_weight if b else weight
        r.font.name = FONT_FACE[wgt]; r.font.size = Pt(size); r.font.bold = True if wgt >= 600 else None
        r.font.color.rgb = rgb(color)

def text(slide, x, y, w, h, txt, style='body', color='text', align='l', anchor='t', nm='text',
         fit=True, where='', max_lines=None, inset=True, size=None, wrap=True, weight=None):
    """txt: str (\\n = new paragraph) or list of str (paragraphs) or list of ('bullet', str)."""
    st = TYPE[style]
    paras = txt if isinstance(txt, list) else str(txt).split('\n')
    flat = '\n'.join(p if isinstance(p, str) else p[1] for p in paras)
    sz = size or (fit_size(flat, style, w, h, where or nm, max_lines=max_lines, weight=weight) if fit else st['size'])
    tb = slide.shapes.add_textbox(E(x), E(y), E(w), E(h))
    tf = tb.text_frame; tf.word_wrap = wrap; tf.vertical_anchor = ANCHOR[anchor]
    if not inset: tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    for i, para in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = ALIGN[align]; p.line_spacing = st.get('lh', 1.2)
        if not isinstance(para, str):
            para = para[1]
            pPr = p._p.get_or_add_pPr(); pPr.set('marL', str(int(12 * 12700))); pPr.set('indent', str(int(-12 * 12700)))
            bu = etree.SubElement(pPr, '{http://schemas.openxmlformats.org/drawingml/2006/main}buChar'); bu.set('char', '•')
        _runs(p, para, weight or st['weight'], sz, color)
    return name(tb, nm)

def set_slot_text(shape, txt, color=None, size=None):
    """Replace text in a template slot keeping the first run's formatting."""
    tf = shape.text_frame; p0 = tf.paragraphs[0]
    r0 = copy.deepcopy(p0.runs[0]._r) if p0.runs else None
    for p in list(tf.paragraphs)[1:]: p._p.getparent().remove(p._p)
    for r in list(p0._p):
        if r.tag.endswith('}r') or r.tag.endswith('}br') or r.tag.endswith('}fld'): p0._p.remove(r)
    lines = str(txt).split('\n')
    for i, line in enumerate(lines):
        if i:
            br = etree.SubElement(p0._p, '{http://schemas.openxmlformats.org/drawingml/2006/main}br')
            if r0 is not None and r0.find('{http://schemas.openxmlformats.org/drawingml/2006/main}rPr') is not None:
                br.append(copy.deepcopy(r0.find('{http://schemas.openxmlformats.org/drawingml/2006/main}rPr')))
        r = copy.deepcopy(r0) if r0 is not None else etree.SubElement(p0._p, '{http://schemas.openxmlformats.org/drawingml/2006/main}r')
        t = r.find('{http://schemas.openxmlformats.org/drawingml/2006/main}t'); t.text = line
        endp = p0._p.find('{http://schemas.openxmlformats.org/drawingml/2006/main}endParaRPr')
        if endp is not None: endp.addprevious(r)
        else: p0._p.append(r)
    if color:
        for r in p0.runs: r.font.color.rgb = rgb(color)
    if size:
        for r in p0.runs: r.font.size = Pt(size)

# ---------- pictures & svg ----------
_svgparts = {}
def _recolor(svg, color):
    if not color: return svg
    hx = '#' + str(rgb(color))
    svg = re.sub(r'#(262626|4D4D4D|4d4d4d|000000)', hx, svg)
    # PowerPoint/Keynote ignore the explicit fill of elements that carry an Office theme class
    # (MsftOfcThm_Text1_*) and paint them with the theme's dark gray. Drop that class and its <style> rule
    # so the explicit fill (the requested color) is what shows.
    svg = re.sub(r'\s+class="MsftOfcThm_Text1_[^"]*"', '', svg)
    svg = re.sub(r'<style>.*?</style>', lambda m: '' if 'MsftOfcThm_Text1_' in m.group(0) and 'MsftOfcThm_Background1_' not in m.group(0) else m.group(0), svg, flags=re.S)
    return svg

def svg_picture(slide, svg_path, x, y, w=None, h=None, color=None, nm='icon', fit='contain'):
    """Embed an SVG (vector, Office 2016+) with a PNG fallback. Keeps aspect ratio inside the box."""
    import cairosvg
    svg = open(svg_path, encoding='utf-8').read()
    svg = _recolor(svg, color)
    m = re.search(r'viewBox="([\d.\-]+) ([\d.\-]+) ([\d.]+) ([\d.]+)"', svg)
    vw, vh = (float(m.group(3)), float(m.group(4))) if m else (1, 1)
    ar = vw / vh
    if w and h:
        if w / h > ar: nw, nh = h * ar, h
        else: nw, nh = w, w / ar
        x, y = x + (w - nw) / 2, y + (h - nh) / 2; w, h = nw, nh
    elif w: h = w / ar
    else: w = h * ar
    png = cairosvg.svg2png(bytestring=svg.encode('utf-8'), output_width=max(64, int(w * 6)))
    pic = slide.shapes.add_picture(io.BytesIO(png), E(x), E(y), E(w), E(h))
    key = hashlib.sha1(svg.encode()).hexdigest()
    pkg = slide.part.package
    part = _svgparts.get((id(pkg), key))
    if part is None:
        part = Part(pkg.next_partname('/ppt/media/image%d.svg'), 'image/svg+xml', pkg, svg.encode('utf-8'))
        _svgparts[(id(pkg), key)] = part
    rid = slide.part.relate_to(part, RT.IMAGE)
    A = 'http://schemas.openxmlformats.org/drawingml/2006/main'
    blip = pic._element.find('.//{%s}blip' % A)
    ext_lst = etree.SubElement(blip, '{%s}extLst' % A)
    ext = etree.SubElement(ext_lst, '{%s}ext' % A); ext.set('uri', '{96DAC541-7B7A-43D3-8B79-37D633B846F1}')
    sb = etree.SubElement(ext, '{http://schemas.microsoft.com/office/drawing/2016/SVG/main}svgBlip',
                          nsmap={'asvg': 'http://schemas.microsoft.com/office/drawing/2016/SVG/main'})
    sb.set('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed', rid)
    return name(pic, nm)

def picture(slide, path, x, y, w=None, h=None, nm='photo', mode='contain'):
    """mode contain: fit inside box keeping aspect; cover: fill box and crop."""
    from PIL import Image
    im = Image.open(path); ar = im.width / im.height
    if w and h and mode == 'contain':
        if w / h > ar: nw, nh = h * ar, h
        else: nw, nh = w, w / ar
        pic = slide.shapes.add_picture(path, E(x + (w - nw) / 2), E(y + (h - nh) / 2), E(nw), E(nh))
    elif w and h and mode == 'cover':
        pic = slide.shapes.add_picture(path, E(x), E(y), E(w), E(h))
        box = w / h
        if ar > box: c = (1 - box / ar) / 2; pic.crop_left = pic.crop_right = c
        else: c = (1 - ar / box) / 2; pic.crop_top = pic.crop_bottom = c
    else:
        pic = slide.shapes.add_picture(path, E(x), E(y), E(w) if w else None, E(h) if h else None)
    return name(pic, nm)

# ---------- assets ----------
ICON_INDEX = kload('assets', 'icons.json')
def icon_path(icon, family='icons'):
    """Resolve an icon id (as listed in assets/icons.json, aliases allowed)."""
    if not icon: return None
    ent = ICON_INDEX['icons'].get(icon) or ICON_INDEX['icons'].get(ICON_INDEX['aliases'].get(icon, ''))
    if not ent:
        LINT.err('icon', f'icon "{icon}" not in assets/icons.json — pick one from the index or propose adding it')
        return None
    return K('assets', ent['file'])

CURRENT_BRAND = {}
def photo_path(ph):
    if not ph: return None
    import glob as _g
    for ext in ('png', 'jpg', 'jpeg'):
        fp = K('assets', 'photos', f'{ph}.{ext}')
        if os.path.exists(fp): return fp
        hits = _g.glob(K('assets', 'brand-assets', '*', '**', f'{ph}.{ext}'), recursive=True)
        if hits:
            owner = os.path.relpath(hits[0], K('assets', 'brand-assets')).split(os.sep)[0]
            if CURRENT_BRAND.get('assets') != owner and owner not in CURRENT_BRAND.get('cross', []):
                LINT.warn('photo', f'"{ph}" is from brand-assets/{owner}, not this deck\'s brand: cross-brand use? declare "cross_brands": ["{owner}"] in the spec')
            return hits[0]
    if os.path.exists(ph): return ph
    LINT.err('photo', f'photo "{ph}" not found in assets/photos'); return None

def icon_disc(slide, icon, x, y, d, disc='blue-500', ink='white', nm='icon'):
    # Brand rule (tokens.icons): any glyph on Cencosud blue is white, whatever the spec asks for.
    ic = TOK.get('icons', {})
    if disc in ic.get('blue_fills', []): ink = ic.get('ink_on_blue', 'white')
    ellipse(slide, x, y, d, disc, nm=nm + '.disc')
    ip = icon_path(icon)
    if ip: svg_picture(slide, ip, x + d * 0.27, y + d * 0.27, d * 0.46, d * 0.46, color=ink, nm=nm + '.glyph')

# ---------- slide cloning (same package) ----------
def clone_slide(prs, src):
    """Deep-copy a slide of the same presentation (shapes + image/chart rels)."""
    new = prs.slides.add_slide(src.slide_layout)
    for sh in list(new.shapes): sh._element.getparent().remove(sh._element)
    rmap = {}
    for rid, rel in src.part.rels.items():
        if rel.reltype in (RT.NOTES_SLIDE, RT.SLIDE_LAYOUT): continue
        if rel.is_external: rmap[rid] = new.part.relate_to(rel.target_ref, rel.reltype, is_external=True)
        else: rmap[rid] = new.part.relate_to(rel.target_part, rel.reltype)
    for el in src.shapes._spTree.iterchildren():
        if el.tag.endswith('}nvGrpSpPr') or el.tag.endswith('}grpSpPr'): continue
        nel = copy.deepcopy(el)
        for node in nel.iter():
            for att in list(node.attrib):
                if att.startswith('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}') and node.attrib[att] in rmap:
                    node.attrib[att] = rmap[node.attrib[att]]
        new.shapes._spTree.append(nel)
    # background
    bg = src._element.cSld.find('{http://schemas.openxmlformats.org/presentationml/2006/main}bg')
    if bg is not None: new._element.cSld.insert(0, copy.deepcopy(bg))
    return new

def find(slide, nm):
    for sh in slide.shapes:
        if sh.name == nm: return sh
    return None

def master_slide(prs, key):
    for s in prs.slides:
        if s._element.cSld.get('name') == key: return s
    raise KeyError(key)

def layout(prs, nm):
    for m in prs.slide_masters:
        for l in m.slide_layouts:
            if l.name == nm: return l
    raise KeyError(nm)

# ---------- organic masks (brand shape) ----------
MASKS = {'landscape': 1.72, 'wide': 1.56, 'classic': 1.28, 'square': 0.99, 'portrait': 0.81}
def masked_photo(slide, path, x, y, w, h, nm='photo', mask=None, flip=False):
    """Crop a rectangular photo to w x h (cover) and cut it with an organic brand mask taken from
    the template's own photo shapes (assets/masks). Already-shaped PNGs (with alpha) are placed as-is."""
    from PIL import Image, ImageOps
    import tempfile
    im = Image.open(path)
    if im.mode == 'RGBA' and im.getchannel('A').getextrema()[0] < 250:
        return picture(slide, path, x, y, w, h, nm=nm, mode='contain')
    ar = w / h
    mk = mask or min(MASKS, key=lambda k: abs(MASKS[k] - ar))
    m = Image.open(K('assets', 'masks', f'{mk}.png')).convert('L')
    if flip: m = ImageOps.mirror(m)
    W = 1200; H = int(W / ar)
    m = m.resize((W, H), Image.LANCZOS)
    im = ImageOps.fit(im.convert('RGB'), (W, H), Image.LANCZOS)
    out = im.convert('RGBA'); out.putalpha(m)
    tmp = tempfile.NamedTemporaryFile(suffix='.png', delete=False).name; out.save(tmp, optimize=True)
    return picture(slide, tmp, x, y, w, h, nm=nm, mode='cover')
