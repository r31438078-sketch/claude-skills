"""The virtual camera: a pinhole camera that moves and turns inside a layered scene made from one photo.

World coordinates are the photo camera's own (OpenCV: x right, y down, z forward). Each layer has a depth map;
the renderer marches every output ray through the layer's depth range on a coarse grid, takes the first point
where the ray passes behind the layer's surface (refined by bisection), smooths the map up to full size and samples
the layer there. Taking the first hit keeps a nearer part of a layer in front of a farther part of the same layer,
so depth steps inside a cut-out stretch slightly instead of tearing or doubling. Layers are composited back to front.
"""
import math

import cv2
import numpy as np


def disp_to_depth(disp, z_near=1.0, z_far=14.0):
    """Relative disparity (1 = nearest) to depth in scene units: nearest thing at z_near, farthest at z_far."""
    return 1.0 / (disp * (1.0 / z_near - 1.0 / z_far) + 1.0 / z_far)


def rot_from(yaw, pitch, roll):
    """Camera-to-world rotation (columns: right, down, forward). Degrees; yaw > 0 looks right, pitch > 0 looks up,
    roll > 0 turns the picture clockwise."""
    y, p, r = map(math.radians, (yaw, pitch, roll))
    f = np.array([math.sin(y) * math.cos(p), -math.sin(p), math.cos(y) * math.cos(p)])
    down_w = np.array([0.0, 1.0, 0.0])
    right = np.cross(down_w, f)
    n = np.linalg.norm(right)
    right = right / n if n > 1e-6 else np.array([1.0, 0, 0])
    down = np.cross(f, right)
    if r:
        c, s = math.cos(r), math.sin(r)
        right, down = c * right - s * down, s * right + c * down
    return np.stack([right, down, f], axis=1)


def look_angles(C, P, off=(0.0, 0.0), roll=0.0):
    """Yaw and pitch that put world point P on the framing centre (normalised offset `off`) seen from C."""
    v = P - C
    yaw = math.degrees(math.atan2(v[0], v[2]))
    pitch = math.degrees(math.atan2(-v[1], math.hypot(v[0], v[2])))
    # correct for the framing offset with two small refinement steps
    for _ in range(3):
        M = rot_from(yaw, pitch, roll)
        q = M.T @ v
        ex, ey = q[0] / q[2] - off[0], q[1] / q[2] - off[1]
        yaw += math.degrees(math.atan(ex))
        pitch -= math.degrees(math.atan(ey))
    return yaw, pitch


def attention_point(alpha, faces, centre, H):
    """Where a viewer looks first: a face inside the subject; else, when the subject's top is narrow (a head on
    a body, an animal's head above a blanket), the middle of that top; else the subject's centre."""
    m = None if alpha is None else alpha > 0.5
    box = None
    if m is not None and m.any():
        n, lab, stats, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8), 8)
        if n > 2:
            m = lab == 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))
        ys, xs = np.where(m)
        box = (xs.min(), ys.min(), xs.max() - xs.min() + 1, ys.max() - ys.min() + 1)
    for f in faces:
        b = f['box']
        fx, fy = b[0] + b[2] / 2, b[1] + b[3] * 0.45
        if box is None or (box[0] - 0.05 * box[2] <= fx <= box[0] + 1.05 * box[2] and box[1] - 0.05 * box[3] <= fy <= box[1] + 1.05 * box[3]):
            return [float(fx), float(fy)]
    if box is None:
        return list(centre)
    x0, y0, bw, bh = box
    band_h = int(max(0.04 * H, 0.15 * bh))
    band = m[y0:y0 + band_h]
    cols = np.where(band.any(0))[0]
    if len(cols) and (cols.max() - cols.min() + 1) < 0.5 * bw:
        by, bx = np.where(band)
        return [float(bx.mean()), float(y0 + by.mean())]
    return [float(xs.mean()), float(ys.mean())]


class Scene3D:
    """Layers of a scene with depth in scene units and the photo camera's intrinsics."""

    def __init__(self, scene, hfov=50.0, z_far=14.0, grid=4):
        meta = scene['meta']
        self.W0, self.H0 = meta['size']
        pw, ph = meta.get('pad', [0, 0])
        ow, oh = self.W0 - 2 * pw, self.H0 - 2 * ph
        self.f0 = (ow / 2) / math.tan(math.radians(hfov) / 2)
        self.cx0, self.cy0 = pw + ow / 2, ph + oh / 2
        self.photo_box = (pw, ph, ow, oh)
        self.grid = grid
        self.z_far = z_far
        self.layers = []
        n = len(scene['layers'])
        for li, L in enumerate(scene['layers']):
            Z = disp_to_depth(np.clip(L['disp'], 0, 1), 1.0, z_far).astype(np.float32)
            a = L['alpha']
            back = li == n - 1
            opaque = back or float(a.min()) > 0.99
            Z = clean_layer_depth(Z, a, back=opaque)
            small = cv2.resize(Z, (max(8, self.W0 // grid), max(8, self.H0 // grid)), interpolation=cv2.INTER_AREA)
            pre = (L['rgb'] * a[..., None]).astype(np.float32)
            self.layers.append({'name': L['name'], 'pre': pre, 'alpha': a.astype(np.float32), 'Z': Z, 'Zs': small,
                                'zmin': float(small.min()), 'zmax': float(small.max()), 'fade': not opaque,
                                # walls pulled out of a depth step open up, so the filled layer behind shows
                                'tear': (not back) and L['name'] in ('foreground', 'background'),
                                'zmed': float(np.median(Z[a > 0.5])) if (a > 0.5).any() else float(np.median(Z))})
        disp = scene['disp']
        sub = meta.get('subject')
        if sub:
            self.subject_px = sub['center']
            self.z_subject = float(disp_to_depth(np.float32(sub['disp']), 1.0, z_far))
        else:
            self.subject_px = [self.cx0, self.cy0]
            self.z_subject = float(disp_to_depth(np.float32(np.percentile(disp, 70)), 1.0, z_far))
        self.faces = meta.get('faces', [])
        sub_layer = next((L for L in self.layers if L['name'] == 'subject'), None)
        self.subject_box = sub['box'] if sub else None
        self.attention_px = attention_point(sub_layer['alpha'] if sub_layer else None, self.faces, self.subject_px, self.H0)

    def point_at(self, px, py, z=None):
        """World point seen at photo pixel (px, py), at depth z (default: the depth map's value there)."""
        if z is None:
            L = self.layers[-1]
            for l in self.layers:
                yi, xi = int(np.clip(py, 0, self.H0 - 1)), int(np.clip(px, 0, self.W0 - 1))
                if l['alpha'][yi, xi] > 0.5:
                    L = l
                    break
            z = float(L['Z'][int(np.clip(py, 0, self.H0 - 1)), int(np.clip(px, 0, self.W0 - 1))])
        return np.array([(px - self.cx0) / self.f0 * z, (py - self.cy0) / self.f0 * z, z])

    # -------------------------------------------------------------------------------------- ray casting
    def grid_for(self, W, H):
        g = self.grid
        gw, gh = (W + g - 1) // g, (H + g - 1) // g
        return g, gw, gh

    def maps(self, cam, W, H, layer, steps=36, refine=6, iters=None):
        """Source-pixel maps (x, y) and camera-space depth for one layer, on the coarse output grid.

        Each ray is marched in equal steps of inverse depth across the layer's own depth range; the first step that
        lands behind the surface brackets the hit, and bisection refines it."""
        g, gw, gh = self.grid_for(W, H)
        us = (np.arange(gw, dtype=np.float32) + 0.5) * g - 0.5
        vs = (np.arange(gh, dtype=np.float32) + 0.5) * g - 0.5
        uu, vv = np.meshgrid(us, vs)
        dx = (uu - (W - 1) / 2) / cam['f'] + cam['off'][0]
        dy = (vv - (H - 1) / 2) / cam['f'] + cam['off'][1]
        M = cam['M']
        rx = M[0, 0] * dx + M[0, 1] * dy + M[0, 2]
        ry = M[1, 0] * dx + M[1, 1] * dy + M[1, 2]
        rz = M[2, 0] * dx + M[2, 1] * dy + M[2, 2]
        C = cam['C']
        ok = rz > 1e-3
        rzs = np.where(ok, rz, 1.0)
        Zs = layer['Zs']
        sx = (Zs.shape[1] - 1) / max(1, self.W0 - 1)
        sy = (Zs.shape[0] - 1) / max(1, self.H0 - 1)
        z_lo = max(layer['zmin'] * 0.985, float(C[2]) + 0.02 * cam['zs'])
        z_hi = layer['zmax'] * 1.015
        if z_hi <= z_lo:  # the camera has passed the whole layer
            dead = np.full(dx.shape, -1e4, np.float32)
            return dead, dead.copy(), np.zeros(dx.shape, np.float32), (gw, gh)

        def probe(iz):
            Zk = 1.0 / iz
            s = (Zk - C[2]) / rzs
            px = self.f0 * (C[0] + s * rx) / Zk + self.cx0
            py = self.f0 * (C[1] + s * ry) / Zk + self.cy0
            zl = cv2.remap(Zs, (px * sx).astype(np.float32), (py * sy).astype(np.float32), cv2.INTER_LINEAR,
                           borderMode=cv2.BORDER_REPLICATE)
            return Zk >= zl

        inv = np.linspace(1.0 / z_lo, 1.0 / z_hi, steps, dtype=np.float32)
        found = ~ok
        lo = np.full(dx.shape, inv[0], np.float32)
        hi = np.full(dx.shape, inv[-1], np.float32)
        for k in range(steps):
            behind = probe(np.full(dx.shape, inv[k], np.float32)) & ~found
            hi = np.where(behind, inv[k], hi)
            found = found | behind
            lo = np.where(found, lo, inv[k])
            if found.all():
                break
        for _ in range(refine):
            mid = 0.5 * (lo + hi)
            behind = probe(mid)
            hi = np.where(behind, mid, hi)
            lo = np.where(behind, lo, mid)
        Zk = 2.0 / (lo + hi)
        s = (Zk - C[2]) / rzs
        px = self.f0 * (C[0] + s * rx) / Zk + self.cx0
        py = self.f0 * (C[1] + s * ry) / Zk + self.cy0
        bad = ~ok | (s <= 0)
        px[bad] = -1e4
        py[bad] = -1e4
        return px.astype(np.float32), py.astype(np.float32), s.astype(np.float32), (gw, gh)

    def stretch(self, cam, px, py, s, layer):
        """How much more a surface is stretched than a flat surface facing the camera would be (1 = not at all), on
        the coarse grid. Large values mark the walls a camera move pulls out of a step in depth."""
        g = self.grid
        pv, pu = np.gradient(px)
        qv, qu = np.gradient(py)
        a, b, c, d = pu / g, pv / g, qu / g, qv / g
        s1 = a * a + b * b + c * c + d * d
        det = np.abs(a * d - b * c)
        smin = np.sqrt(np.maximum(0.5 * (s1 - np.sqrt(np.maximum(s1 * s1 - 4 * det * det, 0))), 1e-12))
        Zs = layer['Zs']
        sx = (Zs.shape[1] - 1) / max(1, self.W0 - 1)
        sy = (Zs.shape[0] - 1) / max(1, self.H0 - 1)
        zsrc = cv2.remap(Zs, (px * sx).astype(np.float32), (py * sy).astype(np.float32), cv2.INTER_LINEAR,
                         borderMode=cv2.BORDER_REPLICATE)
        R = 1.0 / np.maximum(cam['f'] * zsrc / (self.f0 * np.maximum(s, 1e-3)) * smin, 1e-6)
        R[px < -1e3] = 0
        return R

    def render(self, cam, W, H, want_depth=False, near_fade=(0.08, 0.35), cams=None, dof=None):
        """One frame: RGB composite (float32 0..1) and, optionally, camera-space depth.

        cams: per-layer camera overrides by layer name (a subject locked to a body rig, a levitating subject).
        dof: {'aperture': 0..1, 'tiltshift': bool} blurs each layer by its distance from the focus plane."""
        g = self.grid
        out = None
        depth = None
        for li in range(len(self.layers) - 1, -1, -1):
            L = self.layers[li]
            c = (cams or {}).get(L['name'], cam)
            px, py, s, (gw, gh) = self.maps(c, W, H, L)
            back = li == len(self.layers) - 1
            mx = cv2.resize(px, (gw * g, gh * g), interpolation=cv2.INTER_LINEAR)[:H, :W]
            my = cv2.resize(py, (gw * g, gh * g), interpolation=cv2.INTER_LINEAR)[:H, :W]
            if not back:  # rays that miss the layer must stay transparent after smoothing up
                miss = cv2.resize((px < -1e3).astype(np.uint8), (gw * g, gh * g), interpolation=cv2.INTER_NEAREST)[:H, :W] > 0
                mx[miss] = -1e4
                my[miss] = -1e4
            border = cv2.BORDER_REFLECT if back else cv2.BORDER_CONSTANT
            col = cv2.remap(L['pre'], mx, my, cv2.INTER_LINEAR, borderMode=border)
            if back:
                a = np.ones((H, W), np.float32)
            else:
                a = cv2.remap(L['alpha'], mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
            sf = cv2.resize(s, (gw * g, gh * g), interpolation=cv2.INTER_LINEAR)[:H, :W]
            if L['tear']:
                R = self.stretch(c, px, py, s, L)
                keep = 1.0 - np.clip((R - 2.6) / 1.4, 0, 1) ** 2 * (3 - 2 * np.clip((R - 2.6) / 1.4, 0, 1))
                kf = cv2.resize(keep.astype(np.float32), (gw * g, gh * g), interpolation=cv2.INTER_LINEAR)[:H, :W]
                a = a * kf
                col = col * kf[..., None]
            if L['fade'] and near_fade is not None:
                k = np.clip((sf - near_fade[0] * cam['zs']) / ((near_fade[1] - near_fade[0]) * cam['zs']), 0, 1)
                a = a * k
                col = col * k[..., None]
            if dof:
                col, a = dof_blur(col, a, sf, dof, cam.get('focus', cam['zs']), H, back)
            if out is None:
                out = col
                depth = sf
            else:
                out = col + out * (1 - a[..., None])
                if want_depth:
                    depth = sf * a + depth * (1 - a)
        return out, (depth if want_depth else None)

    def coverage(self, cam, W, H, cams=None):
        """Fraction of the output where some layer would be cut off by the edge of the photo: the background
        sampled outside the photo, or a nearer layer whose edge pixels are opaque (its cut edge would show)."""
        bad = None
        for L in self.layers:
            c = (cams or {}).get(L['name'], cam)
            px, py, _, _ = self.maps(c, W, H, L, steps=20, refine=4)
            hit = px > -1e3
            outside = hit & ((px < 0) | (py < 0) | (px > self.W0 - 1) | (py > self.H0 - 1))
            if L is self.layers[-1]:
                b = outside
            else:
                edge_a = cv2.remap(L['alpha'], px, py, cv2.INTER_NEAREST, borderMode=cv2.BORDER_REPLICATE)
                b = outside & (edge_a > 0.5)
            bad = b if bad is None else (bad | b)
        return float(bad.mean())


LEVELS = [0.0, 1.5, 3.0, 6.0, 12.0, 24.0]


def _blur(img, sigma):
    if sigma <= 0:
        return img
    if sigma >= 6:  # blur big radii at a lower resolution: same look, a fraction of the cost
        k = 4 if sigma >= 12 else 2
        h, w = img.shape[:2]
        sm = cv2.resize(img, (max(1, w // k), max(1, h // k)), interpolation=cv2.INTER_AREA)
        sm = cv2.GaussianBlur(sm, (0, 0), sigma / k)
        return cv2.resize(sm, (w, h), interpolation=cv2.INTER_LINEAR)
    return cv2.GaussianBlur(img, (0, 0), sigma)


def dof_blur(col, a, depth, dof, focus, H, opaque):
    """Variable blur by circle of confusion, per layer, on premultiplied colour and alpha together."""
    amax = float(dof.get('aperture', 0.5)) * H * 0.011
    if amax < 0.3:
        return col, a
    if dof.get('tiltshift'):
        y = np.linspace(-1, 1, H, dtype=np.float32)[:, None]
        coc = np.clip((np.abs(y - float(dof.get('band', 0.1))) - 0.18) / 0.6, 0, 1) * amax * 1.4
        coc = np.broadcast_to(coc, a.shape).astype(np.float32)
    else:
        coc = np.clip(np.abs(1.0 - focus / np.maximum(depth, 1e-3)), 0, 2.5) * amax
    top = float(coc.max())
    if top < 0.4:
        return col, a
    rgba = np.dstack([col, a])
    levels = [l for l in LEVELS if l <= top * 1.05] + [l for l in LEVELS if l > top * 1.05][:1]
    stack = [_blur(rgba, l) for l in levels]
    outc = np.zeros_like(rgba)
    for i in range(len(levels) - 1):
        lo, hi = levels[i], levels[i + 1]
        w = np.clip((coc - lo) / (hi - lo), 0, 1)
        inband = (coc >= lo) & ((coc < hi) | (i == len(levels) - 2))
        m = (inband.astype(np.float32))[..., None]
        outc += m * (stack[i] * (1 - w[..., None]) + stack[i + 1] * w[..., None])
    if opaque:
        outc[..., 3] = 1.0
    return outc[..., :3], outc[..., 3]


def clean_layer_depth(Z, alpha, back=False):
    """Depth that a camera ray can follow: a cut-out takes its depth only from its solid core (the matte's soft
    fringe and gaps often carry the background's depth), extended smoothly past its edge; then light smoothing."""
    h, w = Z.shape
    if not back:
        core = cv2.erode((alpha > 0.9).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
        if core.sum() > 64:
            from cs_analyze import fill_masked
            zc = Z[core]
            Z = np.clip(Z, np.percentile(zc, 1), np.percentile(zc, 99))
            Z = fill_masked(Z, ~core).astype(np.float32)
    return cv2.GaussianBlur(Z, (0, 0), max(1.0, 0.004 * min(h, w)))
