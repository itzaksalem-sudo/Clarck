#!/usr/bin/env python3
"""Catch-the-element entrance screen: builds the layer files of the title view from Or's separated components
(catch_elements_components.zip, scene 1774x887).   python3 -I make_title_layers.py COMPONENTS_DIR OUT_DIR
Layers, bottom to top (the same order as the README of the components):
  back   grass + table + 9 holes (opaque, lossy webp q95, the grass is a photo-like texture)
  cr_*   the 4 creatures (tight crops, lossless webp)            -> animated later
  front  the 9 front lips + the 4 corner decorations (transparent full canvas, lossless webp)
  (the hammer is NOT a layer file: the game's own hammer sprite hamU is used, see cgBuild)
  ttl    the title (tight crop)
Prints a JSON with the file names, sizes and the placement of each layer."""
import sys, os, csv, json, hashlib, io
from PIL import Image
C, OUT = sys.argv[1], sys.argv[2]
W, H = 1774, 887
pos = {r['file']: r for r in csv.DictReader(open(C + '/positions.csv'))}
def L(f): return Image.open(C + '/' + f).convert('RGBA')
def place(canvas, f):
    r = pos[f]; canvas.alpha_composite(L(f), (int(r['x']), int(r['y'])))
def save(im, **kw):
    b = io.BytesIO(); im.save(b, 'WEBP', **kw); d = b.getvalue()
    n = hashlib.sha256(d).hexdigest()[:12] + '.webp'
    open(OUT + '/' + n, 'wb').write(d); return 'a/' + n, len(d)
back = L('01_background/grass_background.png')
place(back, '02_table/table_empty.png')
for i in range(1, 10): place(back, '04_holes/hole_%02d.png' % i)
front = Image.new('RGBA', (W, H), (0, 0, 0, 0))
for i in range(1, 10): place(front, '04_holes/hole_%02d_front.png' % i)
for e in ('water', 'fire', 'earth', 'air'): place(front, '07_corner_decorations/decoration_%s.png' % e)
res = {'back': save(back.convert('RGB'), quality=95, method=6), 'front': save(front, lossless=True, method=6)}
res['place'] = {}
for k, f in (('ice', '05_creatures/creature_water.png'), ('fire', '05_creatures/creature_fire.png'),
             ('earth', '05_creatures/creature_earth.png'), ('air', '05_creatures/creature_air.png'),
             ('ttl', '03_title/title.png')):
    res[k] = save(L(f), lossless=True, method=6); r = pos[f]
    res['place'][k] = [int(r['x']), int(r['y']), int(r['width']), int(r['height'])]
print(json.dumps(res, ensure_ascii=False))
