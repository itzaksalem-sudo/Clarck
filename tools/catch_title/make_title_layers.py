#!/usr/bin/env python3
"""Catch-the-element entrance screen: builds the layer files of the title view from Or's separated components
(catch_elements_components.zip, scene 1774x887) and checks them against the original flat picture.
    python3 -I make_title_layers.py COMPONENTS_DIR ORIGINAL_FLAT_PNG OUT_DIR
(ORIGINAL_FLAT_PNG = the old flat title picture, a/fdbed669642e.webp, converted to PNG.)

What is built (bottom to top, the same order the screen is stacked in index.html):
  back    the grass (darkened by the soft shadow of the table, taken from the original picture) + the table + the 9 holes
  cr_*    the 4 creatures: the COMPLETED creatures (09_completed_creatures: whole arms, rocks and hair) registered onto the
          scene (SIFT + a small search) and clipped at the bottom edge of the front lip of their hole
  lips1/2/3  the front lips of the holes, one layer per ROW.  A row's creature is under its own lips but over the lips of the
          row above (the head of a creature in the middle row is in front of the lip of the hole above it)
  deco    the four corner decorations
  ttl     the title
(the hammer is the game's own hammer sprite, see cgBuild in index.html)
Prints a JSON with the file names, sizes and the placement of each layer."""
import sys, os, csv, json, hashlib, io
import numpy as np, cv2
from PIL import Image
from scipy import ndimage as ndi
from scipy.optimize import minimize

C, FLAT, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
W, H = 1774, 887
pos = {r['file']: r for r in csv.DictReader(open(C + '/positions.csv'))}
def P(f): r = pos[f]; return int(r['x']), int(r['y']), int(r['width']), int(r['height'])
def L(f): return Image.open(C + '/' + f).convert('RGBA')
def A(f): return np.asarray(L(f))
def put(canvas, f): x, y, w, h = P(f); canvas.alpha_composite(L(f), (x, y))
def save(im, **kw):
    b = io.BytesIO(); im.save(b, 'WEBP', **kw); d = b.getvalue()
    n = hashlib.sha256(d).hexdigest()[:12] + '.webp'
    open(OUT + '/' + n, 'wb').write(d); return 'a/' + n, len(d)
def tight(rgba):
    a = rgba.getchannel('A'); bb = a.point(lambda v: 255 if v > 0 else 0).getbbox()
    return rgba.crop(bb), bb

# ------------------------------------------------------------------ the shadow of the table (from the original picture)
flat = np.asarray(Image.open(FLAT).convert('RGB'), float)
grass = np.asarray(L('01_background/grass_background.png').convert('RGB'), float)
tx, ty, tw, th = P('02_table/table_empty.png')
ta = np.zeros((H, W)); ta[ty:ty + th, tx:tx + tw] = A('02_table/table_empty.png')[:, :, 3] / 255.
ta = np.maximum(ta, 0)
for e in ('water', 'fire', 'earth', 'air'):            # the decorations, the title and the hammer also cover grass in the original
    f = '07_corner_decorations/decoration_%s.png' % e; x, y, w, h = P(f); ta[y:y + h, x:x + w] = np.maximum(ta[y:y + h, x:x + w], A(f)[:, :, 3] / 255.)
f = '03_title/title.png'; x, y, w, h = P(f); ta[y:y + h, x:x + w] = np.maximum(ta[y:y + h, x:x + w], A(f)[:, :, 3] / 255.)
f = '06_hammer/hammer.png'; x, y, w, h = P(f); ta[y:y + h, x:x + w] = np.maximum(ta[y:y + h, x:x + w], A(f)[:, :, 3] / 255.)
valid = ~ndi.binary_dilation(ta > 0.02, iterations=7)   # grass that is really visible in the original
sig = 9
wgt = ndi.gaussian_filter(valid.astype(float), sig)
# the per-channel ratio original/his-grass (smooth) carries both the soft shadow of the table and the small colour difference between the
# user's regenerated grass and the grass of the original picture; the grass keeps its own texture
def chan(ch):
    n = ndi.gaussian_filter(flat[:, :, ch] * valid, sig); d = ndi.gaussian_filter(grass[:, :, ch] * valid, sig)
    return np.where(wgt > 0.02, n / np.maximum(d, 1e-6), 1.0)
ratio3 = np.stack([chan(0), chan(1), chan(2)], axis=2)
back = (grass * np.clip(ratio3, 0.5, 1.15)).clip(0, 255)
back = Image.fromarray(back.astype('uint8')).convert('RGBA')
put(back, '02_table/table_empty.png')
for i in range(1, 10): put(back, '04_holes/hole_%02d.png' % i)

# ------------------------------------------------------------------ the creatures: completed versions, registered onto the scene
HOLE = {'water': 1, 'fire': 3, 'earth': 5, 'air': 7}
ROW = {1: 1, 2: 1, 3: 1, 4: 2, 5: 2, 6: 2, 7: 3, 8: 3, 9: 3}
PAD = 70
def gray(a): return cv2.cvtColor(a[:, :, :3], cv2.COLOR_RGB2GRAY)
def register(T, S):
    """T: target RGBA (scene scale, tight), S: completed RGBA (large).  Returns the 2x3 matrix mapping S (pre-scaled by s0) to T+PAD."""
    h, w = T.shape[:2]
    s0 = 1.15 * w / S.shape[1]
    Sd = cv2.resize(S, (int(S.shape[1] * s0), int(S.shape[0] * s0)), interpolation=cv2.INTER_AREA)
    sift = cv2.SIFT_create(4000)
    er = lambda a: cv2.erode((a[:, :, 3] > 230).astype(np.uint8) * 255, np.ones((5, 5), np.uint8))
    kT, dT = sift.detectAndCompute(gray(T), er(T)); kS, dS = sift.detectAndCompute(gray(Sd), er(Sd))
    m = cv2.BFMatcher().knnMatch(dS, dT, k=2); good = [a for a, b in m if a.distance < .75 * b.distance]
    ps = np.float32([kS[g.queryIdx].pt for g in good]); pt = np.float32([kT[g.trainIdx].pt for g in good])
    M, inl = cv2.estimateAffinePartial2D(ps, pt, method=cv2.RANSAC, ransacReprojThreshold=2.0, maxIters=5000)
    assert M is not None and inl.sum() >= 12, 'registration failed (%d inliers)' % (0 if inl is None else inl.sum())
    # small refinement: translation + rotation + scale around the SIFT result, minimising the colour difference over the solid part of T
    Tp = np.zeros((h + 2 * PAD, w + 2 * PAD, 4), np.uint8); Tp[PAD:PAD + h, PAD:PAD + w] = T
    solid = ndi.binary_erosion(Tp[:, :, 3] > 250, iterations=4)
    base = M.copy(); base[:, 2] += PAD
    def warp(p):
        dx, dy, da, ds = p
        c = np.array([Tp.shape[1] / 2, Tp.shape[0] / 2])
        R = cv2.getRotationMatrix2D(tuple(c), da, 1 + ds)
        M3 = np.vstack([base, [0, 0, 1]]); R3 = np.vstack([R, [0, 0, 1]])
        MM = (R3 @ M3)[:2]; MM[:, 2] += [dx, dy]
        return cv2.warpAffine(Sd, MM, (Tp.shape[1], Tp.shape[0]), flags=cv2.INTER_CUBIC, borderValue=(0, 0, 0, 0)), MM
    def cost(p):
        Wp, _ = warp(p)
        ok = solid & (Wp[:, :, 3] > 250)
        return np.abs(Tp[:, :, :3].astype(float) - Wp[:, :, :3].astype(float)).mean(axis=2)[ok].mean() + 40 * (1 - ok.sum() / solid.sum())
    c0 = cost((0, 0, 0, 0))
    r = minimize(cost, (0, 0, 0, 0), method='Nelder-Mead', options={'xatol': .02, 'fatol': .01, 'maxiter': 400, 'initial_simplex': [[0, 0, 0, 0], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, .5, 0], [0, 0, 0, .01]]})
    p = r.x if (r.fun < c0 and abs(r.x[0]) < 3 and abs(r.x[1]) < 3 and abs(r.x[2]) < 2 and abs(r.x[3]) < .05) else np.zeros(4)
    Wp, MM = warp(p)
    return Wp, c0, cost(p), int(inl.sum())

lipalpha = {}
for i in range(1, 10):
    x, y, w, h = P('04_holes/hole_%02d_front.png' % i)
    a = np.zeros((H, W)); a[y:y + h, x:x + w] = A('04_holes/hole_%02d_front.png' % i)[:, :, 3] / 255.; lipalpha[i] = a
holeback = {}
for i in range(1, 10):
    x, y, w, h = P('04_holes/hole_%02d.png' % i)
    a = np.zeros((H, W)); a[y:y + h, x:x + w] = A('04_holes/hole_%02d.png' % i)[:, :, 3] / 255.; holeback[i] = a

res = {'place': {}, 'info': {}}
cr_layers = {}
for n, k in (('water', 'ice'), ('fire', 'fire'), ('earth', 'earth'), ('air', 'air')):
    f = '05_creatures/creature_%s.png' % n; x, y, w, h = P(f)
    T = A(f); S = np.asarray(Image.open(C + '/09_completed_creatures/creature_%s_complete.png' % n).convert('RGBA'))
    Wp, c0, c1, ninl = register(T, S)
    canvas = np.zeros((H, W, 4), np.uint8)
    x0, y0 = x - PAD, y - PAD
    xs, ys = max(0, x0), max(0, y0)
    canvas[ys:y0 + Wp.shape[0], xs:x0 + Wp.shape[1]] = Wp[ys - y0:, xs - x0:][:H - ys, :W - xs][:y0 + Wp.shape[0] - ys, :x0 + Wp.shape[1] - xs]
    # clip: nothing of the creature below the lowest solid row of the front lip of its hole (per column);
    # outside the lip's columns: nothing below the vertical middle of the hole
    i = HOLE[n]; lip = lipalpha[i]; hb = holeback[i]
    cols = np.nonzero(hb.max(axis=0) > 0)[0]; rows = np.nonzero(hb.max(axis=1) > 0)[0]
    mid = int((rows.min() + rows.max()) / 2)
    clipy = np.full(W, mid)
    for c in cols:
        solid = np.nonzero(lip[:, c] >= .95)[0]
        clipy[c] = solid.max() if len(solid) else mid
    yy = np.arange(H)[:, None]
    keep = (yy <= clipy[None, :]).astype(float)
    keep = ndi.gaussian_filter(keep, .6)
    canvas[:, :, 3] = (canvas[:, :, 3] * keep).astype(np.uint8)
    im, bb = tight(Image.fromarray(canvas))
    cr_layers[k] = (im, bb)
    res['info'][k] = {'registration_inliers': ninl, 'diff_before': round(float(c0), 2), 'diff_after': round(float(c1), 2), 'bbox': list(bb)}

# ------------------------------------------------------------------ front lips (one layer per row), decorations, title
rows_im = {}
for r in (1, 2, 3):
    cv = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    for i in range(1, 10):
        if ROW[i] == r: put(cv, '04_holes/hole_%02d_front.png' % i)
    rows_im[r] = tight(cv)
deco = Image.new('RGBA', (W, H), (0, 0, 0, 0))
for e in ('water', 'fire', 'earth', 'air'): put(deco, '07_corner_decorations/decoration_%s.png' % e)
deco_t = tight(deco)

res['back'] = save(back.convert('RGB'), quality=95, method=6)
for k, (im, bb) in cr_layers.items():
    res[k] = save(im, lossless=True, method=6); res['place'][k] = [bb[0], bb[1], bb[2] - bb[0], bb[3] - bb[1]]
for r, (im, bb) in rows_im.items():
    res['lips%d' % r] = save(im, lossless=True, method=6); res['place']['lips%d' % r] = [bb[0], bb[1], bb[2] - bb[0], bb[3] - bb[1]]
res['deco'] = save(deco_t[0], lossless=True, method=6); bb = deco_t[1]; res['place']['deco'] = [bb[0], bb[1], bb[2] - bb[0], bb[3] - bb[1]]
res['ttl'] = save(L('03_title/title.png'), lossless=True, method=6); res['place']['ttl'] = list(P('03_title/title.png'))
print(json.dumps(res, ensure_ascii=False))
