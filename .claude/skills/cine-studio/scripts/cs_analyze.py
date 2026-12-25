"""Turn one photo into a layered 3D scene: depth, a subject cut-out, faces, and layers whose hidden parts are
filled in, so a virtual camera can move through the picture without tearing it.

A scene is a folder holding scene.npz (the layers) and previews (depth.png, matte.png, layers.jpg).
"""
import json
import os
import time

import cv2
import numpy as np

import cs_models

IMAGENET_MEAN = np.array([0.485, 0.456, 0.406], np.float32)
IMAGENET_STD = np.array([0.229, 0.224, 0.225], np.float32)


# ----------------------------------------------------------------------------------------------- small helpers
def box(x, r):
    return cv2.boxFilter(x, -1, (2 * r + 1, 2 * r + 1), normalize=True, borderType=cv2.BORDER_REFLECT)


def guided_filter(guide, src, r, eps):
    """He et al. guided filter (grey guide): edges of `src` snap to edges of `guide`."""
    I, p = guide.astype(np.float32), src.astype(np.float32)
    mI, mp = box(I, r), box(p, r)
    vI = box(I * I, r) - mI * mI
    cIp = box(I * p, r) - mI * mp
    a = cIp / (vI + eps)
    b = mp - a * mI
    return box(a, r) * I + box(b, r)


def fill_masked(arr, hole, levels=12):
    """Push-pull fill: values inside `hole` (bool) come smoothly from the surroundings. Works on 2-D or 3-D float arrays."""
    a = arr.astype(np.float32)
    w = (~hole).astype(np.float32)
    if w.min() > 0:
        return a
    pyr = []
    cur_a, cur_w = a * (w[..., None] if a.ndim == 3 else w), w
    for _ in range(levels):
        pyr.append((cur_a, cur_w))
        if min(cur_w.shape[:2]) < 4:
            break
        cur_a = cv2.pyrDown(cur_a)
        cur_w = cv2.pyrDown(cur_w)
    # pull back up
    acc_a, acc_w = pyr[-1]
    for la, lw in reversed(pyr[:-1]):
        up_a = cv2.resize(acc_a, (lw.shape[1], lw.shape[0]), interpolation=cv2.INTER_LINEAR)
        up_w = cv2.resize(acc_w, (lw.shape[1], lw.shape[0]), interpolation=cv2.INTER_LINEAR)
        k = np.clip(lw, 0, 1)
        acc_a = la + (up_a * ((1 - k)[..., None] if la.ndim == 3 else (1 - k)))
        acc_w = lw + up_w * (1 - k)
    out = acc_a / np.maximum(acc_w, 1e-6)[..., None] if a.ndim == 3 else acc_a / np.maximum(acc_w, 1e-6)
    res = a.copy()
    res[hole] = out[hole]
    return res


def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0 + 1e-9), 0, 1)
    return t * t * (3 - 2 * t)


# ----------------------------------------------------------------------------------------------- models
def estimate_depth(rgb, short=518):
    """Relative disparity in [0, 1] (1 = nearest), edge-aligned to the photo."""
    h, w = rgb.shape[:2]
    k = short / min(h, w)
    nh, nw = max(14, round(h * k / 14) * 14), max(14, round(w * k / 14) * 14)
    x = (cv2.resize(rgb, (nw, nh), interpolation=cv2.INTER_AREA) - IMAGENET_MEAN) / IMAGENET_STD
    d = cs_models.session('depth').run(None, {'pixel_values': x.transpose(2, 0, 1)[None].astype(np.float32)})[0][0]
    # flipped copy averaged in: steadier depth at almost no cost in detail
    d2 = cs_models.session('depth').run(None, {'pixel_values': x[:, ::-1].transpose(2, 0, 1)[None].copy().astype(np.float32)})[0][0]
    d = 0.5 * (d + d2[:, ::-1])
    d = cv2.resize(d, (w, h), interpolation=cv2.INTER_CUBIC)
    lo, hi = np.percentile(d, 0.5), np.percentile(d, 99.5)
    d = np.clip((d - lo) / (hi - lo + 1e-6), 0, 1).astype(np.float32)
    grey = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    r = max(2, int(min(h, w) * 0.006))
    return np.clip(guided_filter(grey, d, r, 1e-3), 0, 1).astype(np.float32)


def estimate_matte(rgb):
    """Probability that each pixel belongs to the main subject (IS-Net general use)."""
    h, w = rgb.shape[:2]
    x = cv2.resize(rgb, (1024, 1024), interpolation=cv2.INTER_AREA)
    x = (x / max(1e-6, float(x.max())) - IMAGENET_MEAN).astype(np.float32)  # IS-Net: mean removed, no std scaling
    y = cs_models.session('matte').run(None, {'input_image': x.transpose(2, 0, 1)[None]})[0][0, 0]
    y = (y - y.min()) / (y.max() - y.min() + 1e-6)
    m = cv2.resize(y.astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
    grey = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    m = guided_filter(grey, m, max(2, int(min(h, w) * 0.004)), 1e-4)
    return np.clip(m, 0, 1).astype(np.float32)


def detect_faces(rgb):
    """Faces as dicts: box [x, y, w, h], eyes, nose, mouth (pixel coords in the photo), score."""
    try:
        h, w = rgb.shape[:2]
        s = 960 / max(h, w)
        sm = cv2.resize(cv2.cvtColor((rgb * 255).astype(np.uint8), cv2.COLOR_RGB2BGR), (int(w * s), int(h * s)))
        det = cv2.FaceDetectorYN.create(cs_models.path('face'), '', (sm.shape[1], sm.shape[0]), 0.7, 0.3, 20)
        _, faces = det.detect(sm)
    except Exception:
        return []
    out = []
    for f in ([] if faces is None else faces):
        f = f / s
        out.append({'box': [float(v) for v in f[0:4]], 'eye_r': [float(f[4]), float(f[5])], 'eye_l': [float(f[6]), float(f[7])],
                    'nose': [float(f[8]), float(f[9])], 'mouth': [float((f[10] + f[12]) / 2), float((f[11] + f[13]) / 2)],
                    'score': float(f[14] * s)})
    out.sort(key=lambda d: -d['box'][2] * d['box'][3])
    return out


def inpaint(rgb, hole):
    """Fill `hole` (bool) with LaMa. Crops around the hole so detail is kept; falls back to push-pull."""
    h, w = rgb.shape[:2]
    if not hole.any():
        return rgb.copy()
    ys, xs = np.where(hole)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    side = int(max(y1 - y0, x1 - x0) * 1.6) + 64
    side = min(side, max(h, w))
    cy, cx = (y0 + y1) // 2, (x0 + x1) // 2
    cy0 = int(np.clip(cy - side // 2, 0, max(0, h - side)))
    cx0 = int(np.clip(cx - side // 2, 0, max(0, w - side)))
    cy1, cx1 = min(h, cy0 + side), min(w, cx0 + side)
    crop, chole = rgb[cy0:cy1, cx0:cx1], hole[cy0:cy1, cx0:cx1]
    try:
        img = cv2.resize(crop, (512, 512), interpolation=cv2.INTER_AREA)
        m = (cv2.resize(chole.astype(np.float32), (512, 512), interpolation=cv2.INTER_LINEAR) > 0.01).astype(np.float32)
        img = img * (1 - m[..., None])  # the model must not see what it is asked to replace
        out = cs_models.session('inpaint').run(None, {'image': img.transpose(2, 0, 1)[None].astype(np.float32),
                                                     'mask': m[None, None]})[0][0].transpose(1, 2, 0)
        if out.max() > 2:
            out = out / 255.0
        filled = cv2.resize(np.clip(out, 0, 1).astype(np.float32), (cx1 - cx0, cy1 - cy0), interpolation=cv2.INTER_CUBIC)
    except Exception:
        filled = fill_masked(crop, chole)
    res = rgb.copy()
    k = chole.astype(np.float32)
    res[cy0:cy1, cx0:cx1] = crop * (1 - k[..., None]) + filled * k[..., None]
    return res


def inpaint_tiled(rgb, hole, tile=None):
    """LaMa over a large or scattered hole, one overlapping window at a time (about 2 x 2 windows) so each keeps
    more detail than one pass over the whole picture; the windows are blended where they overlap."""
    h, w = hole.shape
    if not hole.any():
        return rgb.copy()
    tile = tile or int(np.clip(max(h, w) * 0.56, 768, 1400))
    step = tile - 128
    if max(h, w) <= tile:
        return inpaint(rgb, hole)
    def starts(n):
        s = list(range(0, max(1, n - tile) + 1, step))
        if s[-1] + tile < n:
            s.append(n - tile)
        return s
    acc = np.zeros(rgb.shape, np.float32)
    wsum = np.zeros((h, w), np.float32)
    for y0 in starts(h):
        for x0 in starts(w):
            y1, x1 = min(h, y0 + tile), min(w, x0 + tile)
            sub = hole[y0:y1, x0:x1]
            if sub.mean() < 0.002:
                continue
            filled = inpaint(rgb[y0:y1, x0:x1], sub)
            wt = np.outer(np.hanning(y1 - y0 + 2)[1:-1], np.hanning(x1 - x0 + 2)[1:-1]).astype(np.float32) + 1e-4
            acc[y0:y1, x0:x1] += filled * wt[..., None]
            wsum[y0:y1, x0:x1] += wt
    out = rgb.copy()
    m = hole & (wsum > 0)
    out[m] = acc[m] / wsum[m][:, None]
    return out


def build_backdrop(rgb, disp, tau=0.05):
    """What lies just behind the background's own depth steps (a ridge in front of far hills, a tree in front of
    a wall): a band on the near side of each step, filled with LaMa and given the far side's depth. The renderer
    opens the background where a camera move would smear such a step, and this shows through. None when the
    background has no clear step."""
    h, w = disp.shape
    k = 4
    sm = cv2.resize(disp, (max(8, w // k), max(8, h // k)), interpolation=cv2.INTER_AREA)
    disk = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))
    rs = max(1, int(min(sm.shape) * 0.012))
    step = (cv2.dilate(sm, disk(rs)) - cv2.erode(sm, disk(rs))) > tau
    if step.mean() < 0.002:
        return None
    rb = max(2, int(max(sm.shape) * 0.06))
    far = cv2.erode(sm, disk(rb))  # the farthest surface within reach of each pixel
    zone = cv2.dilate(step.astype(np.uint8), disk(rb)) > 0
    band = zone & ((sm - far) > tau)
    band = cv2.morphologyEx(band.astype(np.uint8), cv2.MORPH_CLOSE, disk(2)) > 0
    if band.mean() < 0.004:
        return None
    band_f = cv2.resize(band.astype(np.float32), (w, h), interpolation=cv2.INTER_LINEAR) > 0.5
    far_f = cv2.resize(far, (w, h), interpolation=cv2.INTER_LINEAR)
    col = inpaint_tiled(rgb, band_f)
    d = np.where(band_f, np.minimum(disp, far_f + tau * 0.25), disp).astype(np.float32)
    d = cv2.GaussianBlur(d, (0, 0), max(1.0, min(h, w) * 0.003))
    return col, d, band_f


# ----------------------------------------------------------------------------------------------- layers
def otsu(values, bins=128):
    hist, edges = np.histogram(values, bins=bins, range=(0, 1))
    p = hist / max(1, hist.sum())
    om = np.cumsum(p)
    mu = np.cumsum(p * np.arange(bins))
    mt = mu[-1]
    sb = (mt * om - mu) ** 2 / (om * (1 - om) + 1e-9)
    i = int(np.argmax(sb))
    return edges[i + 1], float(sb[i] / (np.var(np.arange(bins), where=None) + 1e-9))


def build_layers(rgb, disp, matte, max_layers=3, outpaint=0.0):
    """Front-to-back layers [{rgb, alpha, disp, name}] whose hidden parts are filled.

    The subject (from the cut-out, or from a clear depth step) is one layer; what lies in front of it (leaves,
    railings) can be another; the rest is the background, filled where the layers in front hide it."""
    h, w = disp.shape
    area = h * w
    masks, names = [], []
    subj = None
    if matte is not None:
        m = matte > 0.5
        frac = m.mean()
        if 0.005 < frac < 0.8:
            ins, outs = np.median(disp[m]), np.median(disp[~m]) if (~m).any() else 0
            if ins >= outs - 0.05:  # a cut-out behind its background is a mistake of the cut-out
                subj = matte
    if subj is None:
        t, sep = otsu(disp[::4, ::4].ravel())
        near = disp > t
        if 0.03 < near.mean() < 0.6 and sep > 0.35:
            k = max(3, int(min(h, w) * 0.004) | 1)
            subj = cv2.GaussianBlur(near.astype(np.float32), (k, k), 0)
    if subj is not None:
        sub_d = float(np.median(disp[subj > 0.5]))
        # things clearly nearer than the subject and outside it: a foreground layer. A near region that touches the
        # subject is usually a part the cut-out missed (a shoulder, a hand), so it joins the subject instead.
        fg = (disp > sub_d + 0.12) & (subj < 0.3)
        fg = cv2.morphologyEx(fg.astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
        r = max(3, int(min(h, w) * 0.02))
        near_subj = cv2.dilate((subj > 0.5).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1)))
        n, lab, stats, _ = cv2.connectedComponentsWithStats(fg, connectivity=8)
        keep = np.zeros((h, w), bool)
        for i in range(1, n):
            comp = lab == i
            if stats[i, cv2.CC_STAT_AREA] < area * 0.002:
                continue
            if (near_subj[comp] > 0).mean() > 0.04:
                subj = np.maximum(subj, cv2.GaussianBlur(comp.astype(np.float32), (5, 5), 0))
            else:
                keep |= comp
        if max_layers >= 3 and keep.mean() > 0.01:
            masks.append(cv2.GaussianBlur(keep.astype(np.float32), (5, 5), 0))
            names.append('foreground')
        masks.append(subj)
        names.append('subject')
    layers = []
    cur = rgb.copy()
    cur_d = disp.copy()
    covered = np.zeros((h, w), bool)
    grow = max(3, int(min(h, w) * 0.008))
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * grow + 1, 2 * grow + 1))
    for m, name in zip(masks, names):
        a = np.clip(m, 0, 1).astype(np.float32)
        hard = a > 0.5
        # the hole to fill behind the layer covers its whole soft edge (hair, fur), so no fringe stays behind
        hole = cv2.dilate((a > 0.04).astype(np.uint8), kernel) > 0
        bg = inpaint(cur, hole)
        a3 = np.maximum(a, 1e-3)[..., None]
        fg_col = np.clip((cur - (1 - a)[..., None] * bg) / a3, 0, 1)
        col = np.where((a > 0.98)[..., None], cur, np.where((a > 0.05)[..., None], fg_col, cur))
        # depth inside the layer, carried a little past its edge so warping never samples the background's depth
        ld = fill_masked(cur_d, ~hard)
        layers.append({'name': name, 'rgb': col.astype(np.float32), 'alpha': a, 'disp': ld.astype(np.float32)})
        cur = bg
        cur_d = fill_masked(cur_d, hole)
        cur_d = cv2.GaussianBlur(cur_d, (0, 0), max(1.0, grow * 0.5)) * hole + cur_d * (~hole)
        covered |= hole
    layers.append({'name': 'background', 'rgb': cur.astype(np.float32), 'alpha': np.ones((h, w), np.float32),
                   'disp': cur_d.astype(np.float32)})
    back = build_backdrop(cur, cur_d) if max_layers >= 3 else None
    if back is not None:
        layers.append({'name': 'backdrop', 'rgb': back[0].astype(np.float32), 'alpha': np.ones((h, w), np.float32),
                       'disp': back[1]})
    return layers


def pad_for_outpaint(rgb, disp, matte, frac):
    """Grow the canvas by `frac` of its size on every side and fill the new border, for wide moves."""
    h, w = disp.shape
    ph, pw = int(h * frac), int(w * frac)
    rgb2 = cv2.copyMakeBorder(rgb, ph, ph, pw, pw, cv2.BORDER_REFLECT)
    hole = np.ones(rgb2.shape[:2], bool)
    hole[ph:ph + h, pw:pw + w] = False
    filled = rgb2.copy()
    # fill each border strip in pieces so LaMa sees enough context at 512 px
    for (y0, y1, x0, x1) in [(0, ph + h // 3, 0, w + 2 * pw), (h + ph - h // 3, h + 2 * ph, 0, w + 2 * pw),
                             (0, h + 2 * ph, 0, pw + w // 3), (0, h + 2 * ph, w + pw - w // 3, w + 2 * pw)]:
        sub = filled[y0:y1, x0:x1]
        sh = hole[y0:y1, x0:x1]
        if sh.any():
            filled[y0:y1, x0:x1] = inpaint(sub, sh)
    disp2 = fill_masked(cv2.copyMakeBorder(disp, ph, ph, pw, pw, cv2.BORDER_REPLICATE), hole)
    disp2 = np.where(hole, cv2.GaussianBlur(disp2, (0, 0), 8), disp2)
    matte2 = None if matte is None else cv2.copyMakeBorder(matte, ph, ph, pw, pw, cv2.BORDER_CONSTANT, value=0)
    return filled, disp2.astype(np.float32), matte2, (pw, ph)


# ----------------------------------------------------------------------------------------------- the scene
def analyze(photo, out_dir, max_side=2048, layers=3, matte='auto', outpaint=0.0, log=print):
    """Analyse one photo into out_dir/scene.npz (+ previews). Re-uses a finished analysis of the same file."""
    os.makedirs(out_dir, exist_ok=True)
    st = os.stat(photo)
    key = {'photo': os.path.abspath(photo), 'size': st.st_size, 'mtime': int(st.st_mtime), 'max_side': max_side,
           'layers': layers, 'matte': matte, 'outpaint': outpaint, 'v': 5}
    meta_p = os.path.join(out_dir, 'scene.json')
    if os.path.exists(meta_p) and os.path.exists(os.path.join(out_dir, 'scene.npz')):
        try:
            if json.load(open(meta_p)).get('key') == key:
                return load(out_dir)
        except Exception:
            pass
    t0 = time.time()
    bgr = cv2.imread(photo, cv2.IMREAD_COLOR)
    if bgr is None:
        raise RuntimeError(f'cannot read {photo}')
    h, w = bgr.shape[:2]
    if max(h, w) > max_side:
        s = max_side / max(h, w)
        bgr = cv2.resize(bgr, (round(w * s), round(h * s)), interpolation=cv2.INTER_AREA)
    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB).astype(np.float32) / 255.0
    disp = estimate_depth(rgb)
    log(f'  depth {time.time() - t0:.1f}s')
    m = None
    if matte != 'off':
        m = estimate_matte(rgb)
        log(f'  subject cut-out {time.time() - t0:.1f}s')
    faces = detect_faces(rgb)
    pad = (0, 0)
    if outpaint > 0:
        rgb, disp, m, pad = pad_for_outpaint(rgb, disp, m, outpaint)
        faces = [{k: ([v[0] + pad[0], v[1] + pad[1]] + v[2:] if isinstance(v, list) else v) for k, v in f.items()} for f in faces]
        log(f'  extended the picture past its edges {time.time() - t0:.1f}s')
    L = build_layers(rgb, disp, m, max_layers=layers)
    log(f'  {len(L)} layers {time.time() - t0:.1f}s')
    arrays = {}
    for i, l in enumerate(L):
        arrays[f'rgb{i}'] = (np.clip(l['rgb'], 0, 1) * 255).astype(np.uint8)
        arrays[f'a{i}'] = (np.clip(l['alpha'], 0, 1) * 255).astype(np.uint8)
        arrays[f'd{i}'] = l['disp'].astype(np.float16)
    arrays['disp'] = disp.astype(np.float16)
    if m is not None:
        arrays['matte'] = (m * 255).astype(np.uint8)
    np.savez_compressed(os.path.join(out_dir, 'scene.npz'), **arrays)
    subj = next((l for l in L if l['name'] == 'subject'), None)
    meta = {'key': key, 'size': [rgb.shape[1], rgb.shape[0]], 'pad': list(pad), 'layers': [l['name'] for l in L],
            'faces': faces, 'subject': None}
    if subj is not None:
        ys, xs = np.where(subj['alpha'] > 0.5)
        meta['subject'] = {'center': [float(xs.mean()), float(ys.mean())],
                           'box': [int(xs.min()), int(ys.min()), int(xs.max() - xs.min()), int(ys.max() - ys.min())],
                           'disp': float(np.median(disp[subj['alpha'] > 0.5]))}
    json.dump(meta, open(meta_p, 'w'), indent=1)
    previews(out_dir, rgb, disp, m, L)
    log(f'  analysis done in {time.time() - t0:.1f}s')
    return load(out_dir)


def previews(out_dir, rgb, disp, matte, L):
    cv2.imwrite(os.path.join(out_dir, 'depth.png'), cv2.applyColorMap((disp * 255).astype(np.uint8), cv2.COLORMAP_INFERNO))
    if matte is not None:
        cv2.imwrite(os.path.join(out_dir, 'matte.png'), (matte * 255).astype(np.uint8))
    tiles = []
    for l in L:
        chk = ((np.indices(l['alpha'].shape).sum(0) // 24) % 2 * 0.25 + 0.5).astype(np.float32)[..., None]
        t = l['rgb'] * l['alpha'][..., None] + chk * (1 - l['alpha'][..., None])
        tiles.append(cv2.resize(t, (640, int(640 * t.shape[0] / t.shape[1]))))
    sheet = np.hstack(tiles)
    cv2.imwrite(os.path.join(out_dir, 'layers.jpg'), cv2.cvtColor((sheet * 255).astype(np.uint8), cv2.COLOR_RGB2BGR))


def load(out_dir):
    meta = json.load(open(os.path.join(out_dir, 'scene.json')))
    z = np.load(os.path.join(out_dir, 'scene.npz'))
    layers = []
    for i, name in enumerate(meta['layers']):
        layers.append({'name': name, 'rgb': z[f'rgb{i}'].astype(np.float32) / 255.0, 'alpha': z[f'a{i}'].astype(np.float32) / 255.0,
                       'disp': z[f'd{i}'].astype(np.float32)})
    scene = {'meta': meta, 'layers': layers, 'disp': z['disp'].astype(np.float32),
             'matte': z['matte'].astype(np.float32) / 255.0 if 'matte' in z else None, 'dir': out_dir}
    return scene
