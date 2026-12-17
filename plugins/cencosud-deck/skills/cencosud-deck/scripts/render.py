#!/usr/bin/env python3
"""Render a .pptx to PNGs (one per slide) + a contact sheet, to review before delivering.
usage: python render.py deck.pptx outdir [--dpi 80]
Installs the bundled Montserrat into ~/.fonts so LibreOffice measures text like PowerPoint."""
import os, sys, glob, shutil, subprocess, argparse
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from deckkit.kit import require_kit
ROOT = require_kit()
ap = argparse.ArgumentParser(); ap.add_argument('pptx'); ap.add_argument('outdir'); ap.add_argument('--dpi', type=int, default=80)
a = ap.parse_args()
fd = os.path.expanduser('~/.fonts'); os.makedirs(fd, exist_ok=True)
for f in glob.glob(os.path.join(ROOT, 'fonts', '*.ttf')):
    if not os.path.exists(os.path.join(fd, os.path.basename(f))): shutil.copy(f, fd)
subprocess.run(['fc-cache', '-f'], capture_output=True)
os.makedirs(a.outdir, exist_ok=True)
tmp = os.path.join(a.outdir, '_pdf'); os.makedirs(tmp, exist_ok=True)
subprocess.run(['soffice', '--headless', '--convert-to', 'pdf', '--outdir', tmp, a.pptx], capture_output=True, timeout=600)
pdf = glob.glob(os.path.join(tmp, '*.pdf'))[0]
for f in glob.glob(os.path.join(a.outdir, 'slide-*.png')): os.remove(f)
subprocess.run(['pdftoppm', '-r', str(a.dpi), '-png', pdf, os.path.join(a.outdir, 'slide')], check=True)
fs = sorted(glob.glob(os.path.join(a.outdir, 'slide-*.png')))
w, h = Image.open(fs[0]).size; tw, th = w // 2, h // 2; cols = 3
sheet = Image.new('RGB', (cols * (tw + 10) + 10, ((len(fs) + cols - 1) // cols) * (th + 26) + 10), 'white'); d = ImageDraw.Draw(sheet)
for i, f in enumerate(fs):
    im = Image.open(f).resize((tw, th)); x = 10 + (i % cols) * (tw + 10); y = 10 + (i // cols) * (th + 26)
    sheet.paste(im, (x, y + 16)); d.text((x, y), str(i + 1), fill='red')
sheet.save(os.path.join(a.outdir, 'contact-sheet.png'))
shutil.rmtree(tmp); print('rendered', len(fs), 'slides ->', a.outdir)
