#!/usr/bin/env python3
"""Catch-the-element entrance screen: builds the layer files of the title view from Or's separated components
(catch_elements_components.zip, scene 1774x887) and checks them against the original flat picture.
    python3 -I make_title_layers.py COMPONENTS_DIR ORIGINAL_FLAT_PNG OUT_DIR
(ORIGINAL_FLAT_PNG = the old flat title picture, a/fdbed669642e.webp, converted to PNG.)

v216: HIGH RESOLUTION.  The scene is 1774x887 but it is shown 1.5-3.3 times bigger on big and on retina screens, so a layer that is
drawn in scene pixels is soft there.  Every layer is now drawn in more pixels than the scene has, from the biggest source there is:
  creatures   x3  from the COMPLETED creatures (09_completed_creatures, ~1100 px) registered onto the scene (SIFT + a small search)
  decorations x3  from 11_large_decorations (1000-1300 px), registered onto the corner decorations of the scene (one layer per corner)
  lips, title x3  (only the scene-size source exists: a good resampling, no new detail).  The title is also cleaned (a ring of broken pixels
                  between its letters and their outline showed the lawn as green dots) and gets a smooth outline (its outer edge is cut in
                  hard steps that would show as a staircase when it is drawn bigger)
  back        x2  the table + the 9 holes, WITH ALPHA (the lawn is a layer of its own below it, at the scene size)
Every placement is still in SCENE pixels (a layer of s times the pixels has the same box), so the page code does not change with s.

What is built (bottom to top, the same order the screen is stacked in index.html):
  grass   his lawn with the soft shadow of the table and the colour of the original picture (opaque, scene size: a smooth texture)
  back    the table + the 9 holes   (alpha, over the lawn)
  ttl     the title
  deco_*  the four corner decorations
  cr_*    the 4 creatures, clipped at the bottom edge of the front lip of their hole
  lips1/2/3  the front lips of the holes, one layer per ROW.  A row's creature is under its own lips but over the lips of the
          row above (the head of a creature in the middle row is in front of the lip of the hole above it)
(the hammer is the game's own hammer sprite, see cgBuild in index.html)
Prints a JSON with the file names, sizes and the placement of each layer."""
import sys, os, csv, json, hashlib, io
import numpy as np, cv2
from PIL import Image
from scipy import ndimage as ndi
from scipy.optimize import minimize

C, FLAT, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
W, H = 1774, 887
SB, SC, SD, SL, ST = 2, 3, 3, 3, 3          # pixels of the file per pixel of the scene: table+holes, creatures, decorations, lips, title
Q = {'grass': 95, 'back': 92, 'cr': 95, 'deco': 94, 'lips': 95, 'ttl': 96}
os.makedirs(OUT, exist_ok=True)
pos = {r['file']: r for r in csv.DictReader(open(C + '/positions.csv'))}
def P(f): r = pos[f]; return int(r['x']), int(r['y']), int(r['width']), int(r['height'])
def L(f): return Image.open(C + '/' + f).convert('RGBA')
def A(f): return np.asarray(L(f))
def put(canvas, f): x, y, w, h = P(f); canvas.alpha_composite(L(f), (x, y))
def save(im, q, **kw):
    b = io.BytesIO(); im.save(b, 'WEBP', quality=q, alpha_quality=100, method=6, **kw); d = b.getvalue()
    n = hashlib.sha256(d).hexdigest()[:12] + '.webp'
    open(OUT + '/' + n, 'wb').write(d); return 'a/' + n, len(d)

# ------------------------------------------------------------------ resampling that does not leak colour (premultiplied alpha)
def prem(a):
    f = a.astype(np.float32); f[:, :, :3] *= f[:, :, 3:4] / 255.; return f
def unprem(f):
    a = np.clip(f[:, :, 3:4], 0, 255); rgb = np.where(a > .5, f[:, :, :3] * 255. / np.maximum(a, 1e-3), 0)
    return np.concatenate([np.clip(rgb, 0, 255), a], axis=2).round().astype(np.uint8)
def up_crop(rgba, box, s):
    """rgba: (H, W, 4) uint8 of the scene; box = (x0, y0, x1, y1) in scene pixels; returns the box drawn in s times the pixels (Lanczos)"""
    x0, y0, x1, y1 = box; m = 4
    c = np.zeros((y1 - y0 + 2 * m, x1 - x0 + 2 * m, 4), np.uint8)
    xs, ys = max(0, x0 - m), max(0, y0 - m); xe, ye = min(W, x1 + m), min(H, y1 + m)
    c[ys - (y0 - m):ye - (y0 - m), xs - (x0 - m):xe - (x0 - m)] = rgba[ys:ye, xs:xe]
    r = cv2.resize(prem(c), None, fx=s, fy=s, interpolation=cv2.INTER_LANCZOS4)
    return unprem(r[m * s:r.shape[0] - m * s, m * s:r.shape[1] - m * s])
def bbox1x(alpha, thr, s=1, pad=0):
    ys, xs = np.nonzero(alpha > thr); assert len(xs), 'empty layer'
    return (max(0, int(xs.min()) // s - pad), max(0, int(ys.min()) // s - pad), min(W, -(-int(xs.max() + 1) // s) + pad), min(H, -(-int(ys.max() + 1) // s) + pad))
def canvas(): return np.zeros((H, W, 4), np.uint8)
def put_np(cv, f):
    x, y, w, h = P(f); a = A(f)
    d = cv[y:y + h, x:x + w].astype(np.float32); sa = a[:, :, 3:4] / 255.; da = d[:, :, 3:4] / 255.
    oa = sa + da * (1 - sa); o = np.where(oa > 0, (a[:, :, :3] * sa + d[:, :, :3] * da * (1 - sa)) / np.maximum(oa, 1e-6), 0)
    cv[y:y + h, x:x + w] = np.concatenate([o, oa * 255.], axis=2).round().astype(np.uint8)

# ------------------------------------------------------------------ the lawn: his lawn with the soft shadow of the table and the colour of the original picture
# (the same lawn as in v214/v215, at the scene size: it is a smooth texture, so there is no detail to gain from a bigger picture)
flat = np.asarray(Image.open(FLAT).convert('RGB'), float)
grass = np.asarray(L('01_background/grass_background.png').convert('RGB'), float)
tx, ty, tw, th = P('02_table/table_empty.png')
ta = np.zeros((H, W)); ta[ty:ty + th, tx:tx + tw] = A('02_table/table_empty.png')[:, :, 3] / 255.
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
lawn = Image.fromarray((grass * np.clip(ratio3, 0.5, 1.15)).clip(0, 255).astype('uint8')).convert('RGB')

# ------------------------------------------------------------------ back: the table + the 9 holes, with alpha, in SB times the pixels (over the lawn above)
back = canvas()
put_np(back, '02_table/table_empty.png')
for i in range(1, 10): put_np(back, '04_holes/hole_%02d.png' % i)
bb_back = bbox1x(back[:, :, 3], 2, pad=2)
back_hi = Image.fromarray(up_crop(back, bb_back, SB))

# ------------------------------------------------------------------ the creatures: completed versions, registered onto the scene
HOLE = {'water': 1, 'fire': 3, 'earth': 5, 'air': 7}
ROW = {1: 1, 2: 1, 3: 1, 4: 2, 5: 2, 6: 2, 7: 3, 8: 3, 9: 3}
PAD = 70
def gray(a): return cv2.cvtColor(a[:, :, :3], cv2.COLOR_RGB2GRAY)
def register(T, S):
    """T: target RGBA (scene scale, tight), S: completed RGBA (large).  Returns the warped S (scene scale, T+PAD frame), the costs, the
    inliers, and the transform: the 2x3 matrix that maps S pre-scaled by s0 into the T+PAD frame."""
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
    return Wp, c0, cost(p), int(inl.sum()), MM, s0, (Tp.shape[1], Tp.shape[0])
def render_hi(S, MM, s0, size, s):
    """the completed picture S drawn s times bigger into the (T + PAD) frame, with the transform found at scene scale (premultiplied: no colour leaks at the edges)"""
    Sd = cv2.resize(prem(S), None, fx=s0 * s, fy=s0 * s, interpolation=cv2.INTER_AREA)
    M = np.hstack([MM[:, :2], MM[:, 2:3] * s])
    r = cv2.warpAffine(Sd, M, (size[0] * s, size[1] * s), flags=cv2.INTER_CUBIC, borderValue=(0, 0, 0, 0))
    return unprem(r)
def place_hi(Wh, x0, y0, s):
    """a hi-res window whose top-left is the scene pixel (x0, y0) -> a hi-res canvas of the whole scene (s times)"""
    cv = np.zeros((H * s, W * s, 4), np.uint8)
    xs, ys = max(0, x0), max(0, y0); xe, ye = min(W, x0 + Wh.shape[1] // s), min(H, y0 + Wh.shape[0] // s)
    cv[ys * s:ye * s, xs * s:xe * s] = Wh[(ys - y0) * s:(ye - y0) * s, (xs - x0) * s:(xe - x0) * s]
    return cv
def tight_hi(cv, s, thr=0):
    ys, xs = np.nonzero(cv[:, :, 3] > thr); assert len(xs)
    x0, y0 = int(xs.min()) // s, int(ys.min()) // s; x1, y1 = -(-int(xs.max() + 1) // s), -(-int(ys.max() + 1) // s)
    return Image.fromarray(cv[y0 * s:y1 * s, x0 * s:x1 * s]), (x0, y0, x1, y1)

# the front lips: one layer per row (scene pixels first, the hi-res layer is made from them, and the clip below uses the hi-res alpha)
lips_sc = {}
for r in (1, 2, 3):
    cv = canvas()
    for i in range(1, 10):
        if ROW[i] == r: put_np(cv, '04_holes/hole_%02d_front.png' % i)
    lips_sc[r] = cv
bb_lips = {r: bbox1x(lips_sc[r][:, :, 3], 0, pad=0) for r in lips_sc}
lips_hi = {r: Image.fromarray(up_crop(lips_sc[r], bb_lips[r], SL)) for r in lips_sc}
def lip_alpha_hi(i):
    cv = canvas(); put_np(cv, '04_holes/hole_%02d_front.png' % i)
    x0, y0, x1, y1 = bbox1x(cv[:, :, 3], 0, pad=0); h = up_crop(cv, (x0, y0, x1, y1), SC)
    return place_hi(h, x0, y0, SC)[:, :, 3].astype(np.float32) / 255.
def holeback_hi(i):
    cv = canvas(); put_np(cv, '04_holes/hole_%02d.png' % i)
    x0, y0, x1, y1 = bbox1x(cv[:, :, 3], 0, pad=0); h = up_crop(cv, (x0, y0, x1, y1), SC)
    return place_hi(h, x0, y0, SC)[:, :, 3].astype(np.float32) / 255.

res = {'place': {}, 'info': {}}
cr_layers = {}
for n, k in (('water', 'ice'), ('fire', 'fire'), ('earth', 'earth'), ('air', 'air')):
    f = '05_creatures/creature_%s.png' % n; x, y, w, h = P(f)
    T = A(f); S = np.asarray(Image.open(C + '/09_completed_creatures/creature_%s_complete.png' % n).convert('RGBA'))
    Wp, c0, c1, ninl, MM, s0, size = register(T, S)
    Wh = render_hi(S, MM, s0, size, SC)                                    # the completed creature in SC times the pixels
    cv = place_hi(Wh, x - PAD, y - PAD, SC)
    # clip: nothing of the creature below the lowest solid row of the front lip of its hole (per column);
    # outside the lip's columns: nothing below the vertical middle of the hole
    i = HOLE[n]; lip = lip_alpha_hi(i); hb = holeback_hi(i)
    cols = np.nonzero(hb.max(axis=0) > .01)[0]; rows = np.nonzero(hb.max(axis=1) > .01)[0]
    mid = int((rows.min() + rows.max()) / 2)
    clipy = np.full(W * SC, mid)
    for c in cols:
        solid = np.nonzero(lip[:, c] >= .95)[0]
        clipy[c] = solid.max() if len(solid) else mid
    yy = np.arange(H * SC)[:, None]
    keep = ndi.gaussian_filter((yy <= clipy[None, :]).astype(np.float32), .6 * SC)
    cv[:, :, 3] = (cv[:, :, 3] * keep).astype(np.uint8)
    im, bb = tight_hi(cv, SC)
    cr_layers[k] = (im, bb)
    res['info'][k] = {'registration_inliers': ninl, 'diff_before': round(float(c0), 2), 'diff_after': round(float(c1), 2), 'bbox': list(bb), 'px': list(im.size)}

# ------------------------------------------------------------------ decorations: the large pictures registered onto the small ones of the scene
# one layer per corner (each tight: a layer over the whole scene would hold 4 million empty pixels in memory)
deco_layers = {}
for e, k in (('water', 'ice'), ('fire', 'fire'), ('earth', 'earth'), ('air', 'air')):
    f = '07_corner_decorations/decoration_%s.png' % e; x, y, w, h = P(f)
    T = A(f); S = np.asarray(Image.open(C + '/11_large_decorations/decoration_%s.png' % e).convert('RGBA'))
    Wp, c0, c1, ninl, MM, s0, size = register(T, S)
    Wh = render_hi(S, MM, s0, size, SD)
    cvd = place_hi(Wh, x - PAD, y - PAD, SD)
    deco_layers[k] = tight_hi(cvd, SD)
    res['info']['deco_' + k] = {'registration_inliers': ninl, 'diff_before': round(float(c0), 2), 'diff_after': round(float(c1), 2), 'px': list(deco_layers[k][0].size)}

# ------------------------------------------------------------------ the title
def clean_title(a):
    """The title picture has a thin ring of broken pixels between the yellow of the letters and their dark outline (transparent specks and
    half-transparent pixels, left over from cutting it out of the lawn): on the lawn they show as a dotted green line.  Everything that is
    deeper than 3 px inside the outer outline of the title is made solid; its colour comes from the solid pixels around it."""
    al = a[:, :, 3].astype(int)
    tr = al < 128
    lab, n = ndi.label(tr)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    outer = np.isin(lab, list(border))
    dist = ndi.distance_transform_edt(~outer)
    bad = ((al < 255) & (dist > 3)) | (tr & ~outer)
    assert bad.sum() < .03 * al.size, 'too many broken pixels (%d): the cleaning would repaint the title' % bad.sum()
    rgb = cv2.inpaint(a[:, :, :3].copy(), (bad & (al < 250)).astype(np.uint8) * 255, 3, cv2.INPAINT_TELEA)
    out = np.dstack([rgb, np.where(bad, 255, al).astype(np.uint8)])
    res['info']['title_broken_pixels_fixed'] = int(bad.sum())
    return out
def smooth_hi(c, s_, sig=.53, k=3.0):
    """The title is only known at the scene size and its outer outline is cut in hard steps (only 0.4 half-transparent pixels per pixel of outline,
    the other pieces have 1-2): drawn bigger, the steps would show as a staircase.  So the colour is drawn bigger (Lanczos; the colours of the
    outline are bled outwards first, so no dark halo comes in) and the outline gets a smooth contour: the alpha is drawn bigger, blurred a
    little (sig = scene pixels) and made crisp again around its 0.5 level."""
    al = c[:, :, 3]
    _, idx = ndi.distance_transform_edt(~(al >= 200), return_indices=True)
    rgb = np.clip(cv2.resize(c[:, :, :3][idx[0], idx[1]].astype(np.float32), None, fx=s_, fy=s_, interpolation=cv2.INTER_LANCZOS4), 0, 255)
    a = np.clip(cv2.resize(al.astype(np.float32) / 255., None, fx=s_, fy=s_, interpolation=cv2.INTER_CUBIC), 0, 1)
    a = np.clip((ndi.gaussian_filter(a, sig * s_) - .5) * k + .5, 0, 1)
    return np.dstack([rgb, a * 255.]).round().astype(np.uint8)
tf = '03_title/title.png'; bb_t = P(tf)
title_hi = Image.fromarray(smooth_hi(clean_title(A(tf)), ST))

# ------------------------------------------------------------------ files
res['grass'] = save(lawn, Q['grass']); res['place']['grass'] = [0, 0, W, H]
res['back'] = save(back_hi, Q['back']); res['place']['back'] = [bb_back[0], bb_back[1], bb_back[2] - bb_back[0], bb_back[3] - bb_back[1]]
for k, (im, bb) in cr_layers.items():
    res[k] = save(im, Q['cr']); res['place'][k] = [bb[0], bb[1], bb[2] - bb[0], bb[3] - bb[1]]
for r in (1, 2, 3):
    res['lips%d' % r] = save(lips_hi[r], Q['lips']); b = bb_lips[r]; res['place']['lips%d' % r] = [b[0], b[1], b[2] - b[0], b[3] - b[1]]
for k, (im, bb) in deco_layers.items():
    res['deco_' + k] = save(im, Q['deco']); res['place']['deco_' + k] = [bb[0], bb[1], bb[2] - bb[0], bb[3] - bb[1]]
res['ttl'] = save(title_hi, Q['ttl']); res['place']['ttl'] = list(bb_t)
res['scale'] = {'back': SB, 'creatures': SC, 'deco': SD, 'lips': SL, 'title': ST}
print(json.dumps(res, ensure_ascii=False))
