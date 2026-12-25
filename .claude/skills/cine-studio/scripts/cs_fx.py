"""Looks (colour grades) and effects applied to rendered frames. Everything here is deterministic for a seed, so a
re-render gives the same film. Frames are float32 RGB in 0..1; `depth` is camera-space depth in scene units."""
import math

import cv2
import numpy as np

# ------------------------------------------------------------------------------------------------ looks
# exposure (stops), contrast (0 = none), sat (1 = same), temp (+warm / -cool), tint (+magenta / -green),
# shadows / highlights: RGB tints for split toning with their strength, fade (lifted blacks), mono, duo (two colours),
# and the effects that belong to the look.
LOOKS = {
    'natural': dict(desc='No grade: the photo as it is.'),
    'cinematic': dict(contrast=0.25, sat=0.95, shadows=((0.0, 0.35, 0.45), 0.10), highlights=((1.0, 0.62, 0.32), 0.08),
                      fade=0.02, fx=['vignette', 'grain_fine'], desc='Teal shadows and warm skin, gentle contrast.'),
    'teal_orange': dict(contrast=0.35, sat=1.12, shadows=((0.0, 0.45, 0.55), 0.18), highlights=((1.0, 0.55, 0.2), 0.14),
                        fx=['vignette'], desc='Blockbuster teal and orange.'),
    'golden_hour': dict(exposure=0.1, temp=0.55, contrast=0.15, sat=1.1, highlights=((1.0, 0.7, 0.35), 0.12), fx=['bloom', 'leaks_warm'],
                        desc='Warm late-afternoon light with a soft glow.'),
    'blue_hour': dict(exposure=-0.15, temp=-0.5, contrast=0.2, sat=0.9, shadows=((0.1, 0.2, 0.5), 0.15), desc='Cool dusk.'),
    'film_warm': dict(contrast=0.22, sat=0.92, temp=0.25, fade=0.05, highlights=((1.0, 0.8, 0.6), 0.06),
                      fx=['grain', 'halation', 'gate_weave', 'vignette'], desc='Warm motion-picture film: lifted blacks, halation, grain.'),
    'film_cool': dict(contrast=0.2, sat=0.88, temp=-0.15, tint=-0.08, fade=0.05, shadows=((0.1, 0.4, 0.35), 0.1),
                      fx=['grain', 'halation', 'vignette'], desc='Greenish-cool print film.'),
    'bleach_bypass': dict(contrast=0.5, sat=0.45, fade=0.0, fx=['grain', 'vignette'], desc='Silvery, desaturated and hard.'),
    'noir': dict(mono=True, contrast=0.55, exposure=-0.1, fx=['grain', 'vignette_strong'], desc='High-contrast black and white.'),
    'silver': dict(mono=True, contrast=0.2, fade=0.04, fx=['grain_fine'], desc='Soft black and white.'),
    'sepia': dict(mono=True, contrast=0.15, fade=0.06, duo=((0.18, 0.11, 0.06), (1.0, 0.92, 0.75)), fx=['grain', 'vignette', 'dust'],
                  desc='Old brown photograph.'),
    'vintage_70s': dict(contrast=-0.05, sat=0.8, temp=0.35, tint=0.06, fade=0.1, shadows=((0.4, 0.25, 0.1), 0.1),
                        fx=['grain', 'leaks_warm', 'vignette'], desc='Faded 1970s print.'),
    'vhs': dict(contrast=0.1, sat=1.25, fade=0.06, fx=['vhs'], desc='1990s home video.'),
    'y2k_flash': dict(exposure=0.15, contrast=0.4, sat=1.05, temp=-0.2, fx=['flash_pops', 'vignette'],
                      desc='Early-2000s digital camera with flash, a paparazzi feel.'),
    'pastel': dict(exposure=0.2, contrast=-0.2, sat=0.75, fade=0.12, highlights=((1.0, 0.85, 0.9), 0.08), fx=['bloom'],
                   desc='Airy, soft, washed pastel.'),
    'moody': dict(exposure=-0.25, contrast=0.3, sat=0.75, shadows=((0.05, 0.2, 0.18), 0.14), fx=['vignette_strong', 'grain_fine'],
                  desc='Dark, green-shadowed drama.'),
    'neon_night': dict(exposure=-0.1, contrast=0.4, sat=1.35, shadows=((0.25, 0.0, 0.55), 0.2), highlights=((0.0, 0.9, 1.0), 0.14),
                       fx=['bloom', 'chroma'], desc='Cyberpunk magenta and cyan.'),
    'cold_vision': dict(contrast=0.3, sat=0.35, temp=-0.8, shadows=((0.0, 0.2, 0.5), 0.2), fx=['grain_fine'], desc='Icy blue.'),
    'ultraviolet': dict(contrast=0.35, sat=1.2, duo=((0.12, 0.0, 0.3), (0.95, 0.4, 1.0)), mono=True, fx=['bloom'],
                        desc='Purple ultraviolet light.'),
    'infrared': dict(infrared=True, contrast=0.25, fx=['bloom'], desc='False-colour infrared: foliage turns pink-white.'),
    'two_tone': dict(mono=True, contrast=0.4, duo=((0.05, 0.1, 0.35), (1.0, 0.45, 0.35)), desc='Two-colour duotone.'),
    'day_for_night': dict(exposure=-1.1, contrast=0.25, sat=0.5, temp=-0.9, shadows=((0.0, 0.1, 0.35), 0.2), fx=['vignette_strong'],
                          desc='Daylight graded to look like moonlight.'),
    'dreamy': dict(exposure=0.15, contrast=-0.1, sat=0.9, fade=0.06, fx=['bloom_strong', 'leaks_soft'], desc='Glowing soft focus.'),
    'comic': dict(stylize='comic', sat=1.3, contrast=0.3, desc='Inked outlines and flat colour.'),
    'sketch': dict(stylize='sketch', desc='Pencil drawing.'),
    'painting': dict(stylize='paint', sat=1.15, contrast=0.1, desc='Painterly brush strokes.'),
}

FX_INFO = {
    'grain': 'Film grain (moves every frame).', 'grain_fine': 'Fine, subtle grain.',
    'vignette': 'Darkened corners.', 'vignette_strong': 'Heavy dark corners.',
    'bloom': 'Glow around bright areas.', 'bloom_strong': 'Strong dreamy glow.', 'halation': 'Red film glow around highlights.',
    'chroma': 'Chromatic aberration at the edges.', 'letterbox': 'Cinema bars, 2.39:1.',
    'leaks_warm': 'Warm light leaks drifting in.', 'leaks_soft': 'Soft pastel light leaks.',
    'dust': 'Film dust and scratches.', 'flicker': 'Projector exposure flicker.', 'gate_weave': 'Slight film-gate jitter.',
    'fog': 'Depth fog: far things fade into haze.', 'haze_warm': 'Warm sunlit haze by depth.',
    'dust_motes': 'Floating dust motes in the light, at their true depth.', 'snow': 'Falling snow with depth.',
    'rain': 'Rain streaks with depth.', 'embers': 'Rising embers.', 'petals': 'Drifting petals.',
    'bokeh': 'Out-of-focus light orbs.', 'sparkles': 'Twinkling sparkles.', 'fireflies': 'Glowing fireflies.',
    'light_sweep': 'A light sweep gliding across the frame.', 'glitch': 'Digital glitches.', 'vhs': 'VHS tape look.',
    'lidar': 'A depth scan sweeping through the scene.', 'flash_in': 'A white flash at the start.',
    'flash_pops': 'Camera flashes popping.', 'speed_lines': 'Zoom-blur speed streaks.', 'god_rays': 'Light rays from the brightest area.',
    'scanlines': 'CRT scanlines.', 'shake_blur': 'Directional blur on shaky frames.',
}

LUMA = np.array([0.2126, 0.7152, 0.0722], np.float32)


def luma(x):
    return x @ LUMA


def saturate(img, s):
    l = luma(img)[..., None]
    return np.clip(l + (img - l) * s, 0, 1)


def grade(img, L):
    x = img.astype(np.float32)
    if L.get('infrared'):
        r, g, b = x[..., 0], x[..., 1], x[..., 2]
        x = np.dstack([np.clip(g * 1.1 + 0.15 * r, 0, 1), np.clip(0.55 * r + 0.35 * g, 0, 1), np.clip(0.3 * b + 0.5 * r, 0, 1)])
    if L.get('exposure'):
        x = x * (2 ** L['exposure'])
    t, tn = L.get('temp', 0.0), L.get('tint', 0.0)
    if t or tn:
        x = x * np.array([1 + 0.12 * t, 1 - 0.06 * tn, 1 - 0.12 * t], np.float32)
    x = np.clip(x, 0, 1)
    c = L.get('contrast', 0.0)
    if c:
        piv = 0.45
        k = 1 + 2.2 * c
        x = np.clip(1 / (1 + np.exp(-k * 4 * (x - piv))), 0, 1) * c + x * (1 - c) if c > 0 else x * (1 + c) + piv * (-c)
        x = np.clip(x, 0, 1)
    if L.get('mono'):
        l = luma(x)
        if L.get('duo'):
            a, b = np.array(L['duo'][0], np.float32), np.array(L['duo'][1], np.float32)
            x = a + (b - a) * l[..., None]
        else:
            x = np.repeat(l[..., None], 3, axis=2)
    elif L.get('sat', 1.0) != 1.0:
        x = saturate(x, L['sat'])
    l = luma(x)[..., None]
    if L.get('shadows'):
        col, s = L['shadows']
        w = (1 - l) ** 2 * s
        x = x * (1 - w) + np.array(col, np.float32) * w
    if L.get('highlights'):
        col, s = L['highlights']
        w = l ** 2 * s
        x = x * (1 - w) + np.array(col, np.float32) * w
    if L.get('fade'):
        x = x * (1 - L['fade']) + L['fade'] * 0.55 * (1 - luma(x)[..., None]) + L['fade'] * 0.08
    return np.clip(x, 0, 1).astype(np.float32)


def stylize(img, kind):
    u8 = (np.clip(img, 0, 1) * 255).astype(np.uint8)
    bgr = cv2.cvtColor(u8, cv2.COLOR_RGB2BGR)
    if kind == 'sketch':
        g = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
        inv = 255 - g
        bl = cv2.GaussianBlur(inv, (0, 0), 8)
        sk = cv2.divide(g, 255 - bl, scale=256)
        sk = np.clip(sk.astype(np.float32) / 255 * 1.05, 0, 1)
        paper = np.array([0.98, 0.96, 0.92], np.float32)
        return (sk[..., None] * paper).astype(np.float32)
    if kind == 'comic':
        sm = cv2.bilateralFilter(bgr, 9, 60, 9)
        # flat colour: 7 levels per channel, white stays white (integer maths on uint8 wrapped 255 round to 4)
        sm = (np.round(sm.astype(np.float32) * (6 / 255.0)) * (255.0 / 6)).astype(np.uint8)
        g = cv2.medianBlur(cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY), 7)
        edges = cv2.adaptiveThreshold(g, 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY, 9, 4)
        out = cv2.bitwise_and(sm, sm, mask=edges)
        return cv2.cvtColor(out, cv2.COLOR_BGR2RGB).astype(np.float32) / 255
    if kind == 'paint':
        out = cv2.bilateralFilter(bgr, 9, 75, 75)
        out = cv2.bilateralFilter(out, 9, 75, 75)
        k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
        out = cv2.morphologyEx(out, cv2.MORPH_OPEN, k)
        return cv2.cvtColor(out, cv2.COLOR_BGR2RGB).astype(np.float32) / 255
    return img


# ------------------------------------------------------------------------------------------------ lens
_FISH = {}


def fisheye(img, k):
    H, W = img.shape[:2]
    key = (W, H, round(k, 3))
    if key not in _FISH:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        nx, ny = (xx - W / 2) / (W / 2), (yy - H / 2) / (W / 2)
        r = np.sqrt(nx * nx + ny * ny)
        scale = (1 + k * r * r) / (1 + k * 0.55)
        _FISH[key] = ((nx * scale) * (W / 2) + W / 2, (ny * scale) * (W / 2) + H / 2)
    mx, my = _FISH[key]
    out = cv2.remap(img, mx.astype(np.float32), my.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return out


def levitate_shadow(img, shot, t):
    """A soft contact shadow under a lifted subject."""
    p = shot.p
    lift = p['levitate'] * shot.k * min(1.0, t * 1.3)
    sub = shot.s3d.layers[0] if shot.s3d.layers[0]['name'] == 'subject' else next(
        (l for l in shot.s3d.layers if l['name'] == 'subject'), None)
    if sub is None:
        return img
    H, W = img.shape[:2]
    a = cv2.resize(sub['alpha'], (W, H), interpolation=cv2.INTER_AREA)
    ys = np.where(a.max(axis=1) > 0.5)[0]
    if not len(ys):
        return img
    bottom = int(ys.max())
    band = np.zeros_like(a)
    h = max(4, int(H * 0.03))
    cols = a[max(0, bottom - h):bottom + 1].max(axis=0)
    band[min(H - 1, bottom):min(H, bottom + h)] = cols[None, :]
    sh = cv2.GaussianBlur(band, (0, 0), max(2, H * 0.012) * (1 + 3 * lift)) * (0.55 - 0.3 * min(1, lift * 8))
    return img * (1 - sh[..., None])


# ------------------------------------------------------------------------------------------------ particles
class Particles:
    KINDS = {
        'dust_motes': dict(n=200, size=(0.9, 2.2), vel=(0.02, -0.01, 0.0), jitter=0.05, color=(1.0, 0.9, 0.74), add=True, a=0.32, glow=1.2, defocus=1.0),
        'snow': dict(n=420, size=(1.5, 4.5), vel=(0.02, 0.22, 0.0), jitter=0.08, color=(1.0, 1.0, 1.0), add=False, a=0.9, glow=1.2, defocus=0.8),
        'rain': dict(n=520, size=(0.8, 1.6), vel=(0.04, 1.6, 0.0), jitter=0.0, color=(0.85, 0.9, 1.0), add=True, a=0.35, streak=True),
        'embers': dict(n=140, size=(1.2, 3.2), vel=(0.03, -0.25, 0.0), jitter=0.12, color=(1.0, 0.45, 0.1), add=True, a=0.9, glow=3.5, flicker=True),
        'petals': dict(n=90, size=(3.0, 6.0), vel=(0.12, 0.12, 0.0), jitter=0.15, color=(1.0, 0.72, 0.8), add=False, a=0.95, glow=0.6, petal=True, defocus=0.6),
        'bokeh': dict(n=36, size=(14, 40), vel=(0.01, -0.01, 0.0), jitter=0.02, color=(1.0, 0.85, 0.6), add=True, a=0.22, glow=1.0, near=True),
        'sparkles': dict(n=90, size=(1.5, 3.5), vel=(0.0, 0.0, 0.0), jitter=0.0, color=(1.0, 1.0, 0.9), add=True, a=1.0, glow=3.0, twinkle=True),
        'fireflies': dict(n=60, size=(1.5, 3.0), vel=(0.03, -0.02, 0.0), jitter=0.2, color=(0.85, 1.0, 0.45), add=True, a=0.9, glow=5.0, flicker=True, defocus=0.6),
    }

    def __init__(self, kind, shot, seed=3, density=1.0):
        self.kind, self.cfg, self.shot = kind, self.KINDS[kind], shot
        rng = np.random.default_rng(seed + hash(kind) % 1000)
        n = int(self.cfg['n'] * density)
        zs = shot.zs
        # a box in front of the photo camera, from just in front of it to beyond the subject
        z = rng.uniform(0.25, 3.0, n) * zs if not self.cfg.get('near') else rng.uniform(0.15, 0.6, n) * zs
        spread = z / shot.s3d.f0 * max(shot.s3d.W0, shot.s3d.H0) * 0.75
        self.P = np.stack([rng.uniform(-1, 1, n) * spread, rng.uniform(-1, 1, n) * spread * 0.7, z], 1)
        self.size = rng.uniform(*self.cfg['size'], n)
        self.phase = rng.uniform(0, 2 * math.pi, n)
        self.rng = rng

    def draw(self, img, depth, i, fps):
        cfg, shot = self.cfg, self.shot
        H, W = img.shape[:2]
        t = i / max(1, shot.n - 1)
        cam = shot.camera(t)
        sec = i / fps
        v = np.array(cfg['vel'], np.float32) * shot.zs
        P = self.P + v[None, :] * sec
        if cfg.get('jitter'):
            P = P + np.stack([np.sin(sec * 0.9 + self.phase), np.cos(sec * 0.7 + self.phase * 1.3), 0 * self.phase], 1) * cfg['jitter'] * shot.zs * 0.2
        # wrap vertically so the effect never runs out
        span = np.abs(self.P[:, 2]) / shot.s3d.f0 * shot.s3d.H0 * 0.75
        P[:, 1] = ((P[:, 1] + span) % (2 * span)) - span
        q = (P - cam['C']) @ cam['M']
        ok = q[:, 2] > 0.05 * shot.zs
        u = cam['f'] * q[:, 0] / np.maximum(q[:, 2], 1e-3) + W / 2
        vv = cam['f'] * q[:, 1] / np.maximum(q[:, 2], 1e-3) + H / 2
        ok &= (u > -50) & (u < W + 50) & (vv > -50) & (vv < H + 50)
        scale = H / 1080.0
        # particles away from the focus distance are drawn larger, dimmer and softer, as a lens would show them
        dfc = float(cfg.get('defocus', 0.0))
        focus = cam.get('focus', shot.zs)
        sig_levels = [0.0, 2.0, 4.5, 9.0]
        layers = {k: (np.zeros((H, W, 3), np.float32), np.zeros((H, W), np.float32)) for k in range(len(sig_levels))}
        for j in np.where(ok)[0]:
            x, y, d = int(u[j]), int(vv[j]), q[j, 2]
            if depth is not None and 0 <= x < W and 0 <= y < H and depth[y, x] < d * 0.97:
                continue  # behind something in the scene
            r = max(0.6, self.size[j] * scale * (shot.zs / d) ** 0.85)
            a = cfg['a']
            lvl = 0
            if dfc:
                coc = min(2.5, abs(1.0 - focus / max(d, 1e-3))) * dfc * H * 0.006
                if coc > 1.0:
                    lvl = int(np.argmin([abs(coc * 0.55 - s_) for s_ in sig_levels]))
                    rr = max(r, coc * 0.6)
                    a *= max(0.18, (r / rr) ** 1.2)
                    r = rr
            layer, alpha = layers[lvl]
            if cfg.get('flicker'):
                a *= 0.5 + 0.5 * math.sin(sec * 6 + self.phase[j] * 3)
            if cfg.get('twinkle'):
                a *= max(0.0, math.sin(sec * 3 + self.phase[j] * 5)) ** 3
            col = tuple(float(c) * a for c in cfg['color'])
            if cfg.get('streak'):
                L = int(r * 14)
                cv2.line(layer, (x, y), (x + int(r * 1.5), y + L), col, max(1, int(r)), cv2.LINE_AA)
                cv2.line(alpha, (x, y), (x + int(r * 1.5), y + L), a, max(1, int(r)), cv2.LINE_AA)
            elif cfg.get('petal'):
                ang = (sec * 90 + self.phase[j] * 57) % 180
                cv2.ellipse(layer, (x, y), (int(r * 1.6), max(1, int(r * 0.8))), ang, 0, 360, col, -1, cv2.LINE_AA)
                cv2.ellipse(alpha, (x, y), (int(r * 1.6), max(1, int(r * 0.8))), ang, 0, 360, a, -1, cv2.LINE_AA)
            else:
                cv2.circle(layer, (x, y), int(math.ceil(r)), col, -1, cv2.LINE_AA)
                cv2.circle(alpha, (x, y), int(math.ceil(r)), a, -1, cv2.LINE_AA)
        g = cfg.get('glow', 1.0) * scale
        layer = np.zeros((H, W, 3), np.float32)
        alpha = np.zeros((H, W), np.float32)
        for lvl, (ly, al) in layers.items():
            if not al.any():
                continue
            sg = max(g, sig_levels[lvl] * scale * 2)
            if sg > 0.5:
                ly = cv2.GaussianBlur(ly, (0, 0), sg)
                al = cv2.GaussianBlur(al, (0, 0), sg)
            layer += ly
            alpha += al
        if cfg['add']:
            return np.clip(img + layer * 1.6, 0, 1)
        alpha = np.clip(alpha, 0, 1)[..., None]
        colr = layer / np.maximum(alpha, 1e-3)
        return img * (1 - alpha) + np.clip(colr, 0, 1) * alpha


# ------------------------------------------------------------------------------------------------ the chain
class Chain:
    """Per-frame effects in a fixed, film-like order: scene (fog, particles) -> optics (bloom, halation, chroma,
    vignette) -> grade -> stock (grain, dust, flicker, weave) -> frame (letterbox, flashes)."""

    def __init__(self, look=None, fx=(), W=1920, H=1080, fps=30, n=150, shot=None, seed=7, opts=None):
        self.L = dict(LOOKS.get(look or 'natural', {}))
        if look and look not in LOOKS:
            raise KeyError(f'unknown look {look!r}; run "looks" to list them')
        self.fx = list(dict.fromkeys(list(self.L.get('fx', [])) + list(fx or [])))
        for f in self.fx:
            if f not in FX_INFO:
                raise KeyError(f'unknown effect {f!r}; run "effects" to list them')
        self.W, self.H, self.fps, self.n, self.shot, self.seed = W, H, fps, n, shot, seed
        self.rng = np.random.default_rng(seed)
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) / math.sqrt(2)
        self.vig = r
        self.particles = [Particles(k, shot, seed) for k in self.fx if k in Particles.KINDS] if shot else []
        self.grain_tiles = None
        self.opts = opts or {}

    def _grain(self, img, i, amt, size):
        if self.grain_tiles is None:
            rng = np.random.default_rng(self.seed + 11)
            h, w = self.H // 2 + 8, self.W // 2 + 8
            self.grain_tiles = [cv2.GaussianBlur(rng.normal(0, 1, (h, w)).astype(np.float32), (0, 0), 0.6) for _ in range(6)]
        tile = self.grain_tiles[i % 6]
        ox, oy = (i * 37) % 8, (i * 53) % 8
        g = cv2.resize(tile[oy:oy + self.H // 2, ox:ox + self.W // 2], (self.W, self.H), interpolation=cv2.INTER_LINEAR if size > 1 else cv2.INTER_NEAREST)
        l = luma(img)
        w = (0.35 + 1.2 * l * (1 - l))[..., None]  # grain shows most in the mid-tones, as on film
        return np.clip(img + g[..., None] * amt * w, 0, 1)

    def apply(self, img, depth, i):
        fx, H, W = self.fx, self.H, self.W
        t = i / max(1, self.n - 1)
        sec = i / self.fps
        zs = self.shot.zs if self.shot else 1.0
        x = img
        # -- scene
        if depth is not None and ('fog' in fx or 'haze_warm' in fx):
            dens = 0.33
            col = np.array([0.78, 0.82, 0.86] if 'fog' in fx else [1.0, 0.86, 0.66], np.float32)
            f = 1 - np.exp(-dens * np.maximum(0, depth / zs - 0.9))
            x = x * (1 - f[..., None]) + col * f[..., None]
        for p in self.particles:
            x = p.draw(x, depth, i, self.fps)
        if 'lidar' in fx and depth is not None:
            x = lidar(x, depth / zs, t)
        if 'god_rays' in fx:
            x = god_rays(x)
        if 'light_sweep' in fx:
            pos = -0.4 + 1.8 * t
            yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
            band = np.exp(-(((xx / W) + (yy / H) * 0.5 - pos * 1.5) / 0.06) ** 2)
            x = 1 - (1 - x) * (1 - (band * 0.35 * (0.4 + luma(x)))[..., None])
        # -- optics
        if 'bloom' in fx or 'bloom_strong' in fx or 'halation' in fx:
            l = luma(x)
            hi = np.clip((l - 0.68) / 0.32, 0, 1)[..., None] * x
            sm = cv2.resize(hi, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
            if 'bloom' in fx or 'bloom_strong' in fx:
                b = cv2.resize(cv2.GaussianBlur(sm, (0, 0), H * 0.012), (W, H))
                k = 0.9 if 'bloom_strong' in fx else 0.45
                x = 1 - (1 - x) * (1 - np.clip(b * k, 0, 1))
            if 'halation' in fx:
                hm = cv2.resize(cv2.GaussianBlur(luma(sm)[..., None].repeat(3, 2), (0, 0), H * 0.006), (W, H))
                x = np.clip(x + hm * np.array([0.32, 0.08, 0.02], np.float32), 0, 1)
        if 'chroma' in fx:
            k = 0.0025
            M1 = cv2.getRotationMatrix2D((W / 2, H / 2), 0, 1 + k)
            M2 = cv2.getRotationMatrix2D((W / 2, H / 2), 0, 1 - k)
            r = cv2.warpAffine(x[..., 0], M1, (W, H), borderMode=cv2.BORDER_REFLECT)
            b = cv2.warpAffine(x[..., 2], M2, (W, H), borderMode=cv2.BORDER_REFLECT)
            x = np.dstack([r, x[..., 1], b])
        if 'speed_lines' in fx:
            x = zoom_blur(x, 0.06 + 0.04 * math.sin(sec * 3))
        # -- grade
        if self.L.get('stylize'):
            x = stylize(x, self.L['stylize'])
        x = grade(x, self.L)
        if 'vignette' in fx or 'vignette_strong' in fx:
            k = 0.55 if 'vignette_strong' in fx else 0.3
            x = x * (1 - k * np.clip(self.vig - 0.35, 0, 1) ** 1.6 / 0.42)[..., None]
        if 'leaks_warm' in fx or 'leaks_soft' in fx:
            x = light_leak(x, sec, warm='leaks_warm' in fx, seed=self.seed)
        # -- stock
        if 'gate_weave' in fx:
            dx, dy = 0.6 * math.sin(sec * 7.3 + 1), 0.8 * math.sin(sec * 5.1)
            x = cv2.warpAffine(x, np.float32([[1, 0, dx], [0, 1, dy]]), (W, H), borderMode=cv2.BORDER_REFLECT)
        if 'flicker' in fx or 'dust' in fx:
            x = x * (1 + 0.025 * math.sin(sec * 23.0) * math.sin(sec * 3.1))
        if 'dust' in fx:
            x = dust(x, i, self.rng)
        if 'grain' in fx:
            x = self._grain(x, i, 0.045, 2)
        elif 'grain_fine' in fx:
            x = self._grain(x, i, 0.022, 1)
        if 'vhs' in fx:
            x = vhs(x, i, sec)
        if 'scanlines' in fx:
            x = x * (0.88 + 0.12 * (np.arange(H) % 3 != 0)[:, None, None])
        if 'glitch' in fx:
            x = glitch(x, i, self.seed)
        # -- frame
        if 'flash_in' in fx and sec < 0.4:
            a = 0.7 * max(0.0, 1 - sec / 0.4) ** 2  # a pop of light, never a blank white frame
            x = x * (1 - a) + a
        if 'flash_pops' in fx:
            for k, ts in enumerate([0.12, 0.55, 0.83]):
                d = sec - ts * self.n / self.fps
                if 0 <= d < 0.2:
                    a = (1 - d / 0.2) ** 2 * 0.85
                    x = x * (1 - a) + a
        if 'letterbox' in fx:
            bh = int(round((H - W / 2.39) / 2))
            if bh > 0:
                x = x.copy()
                x[:bh] = 0
                x[H - bh:] = 0
        return np.clip(x, 0, 1).astype(np.float32)


def zoom_blur(x, k, n=8):
    H, W = x.shape[:2]
    acc = x.copy()
    for j in range(1, n):
        s = 1 + k * j / n
        M = cv2.getRotationMatrix2D((W / 2, H / 2), 0, s)
        acc += cv2.warpAffine(x, M, (W, H), borderMode=cv2.BORDER_REFLECT)
    return acc / n


def god_rays(x, n=24):
    H, W = x.shape[:2]
    sm = cv2.resize(x, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    l = luma(sm)
    y0, x0 = np.unravel_index(np.argmax(cv2.GaussianBlur(l, (0, 0), 6)), l.shape)
    hi = np.clip((l - 0.75) / 0.25, 0, 1)[..., None] * sm
    acc = np.zeros_like(hi)
    for j in range(n):
        s = 1 + 0.35 * j / n
        M = cv2.getRotationMatrix2D((float(x0), float(y0)), 0, s)
        acc += cv2.warpAffine(hi, M, (W // 4, H // 4)) * (1 - j / n)
    rays = cv2.resize(acc / n * 2.2, (W, H))
    return 1 - (1 - x) * (1 - np.clip(rays, 0, 1))


def light_leak(x, sec, warm=True, seed=1):
    H, W = x.shape[:2]
    rng = np.random.default_rng(seed)
    cols = [(1.0, 0.45, 0.12), (1.0, 0.25, 0.35), (1.0, 0.78, 0.3)] if warm else [(0.9, 0.6, 1.0), (0.5, 0.8, 1.0), (1.0, 0.8, 0.9)]
    yy, xx = np.mgrid[0:H // 4, 0:W // 4].astype(np.float32)
    acc = np.zeros((H // 4, W // 4, 3), np.float32)
    for k, c in enumerate(cols):
        ph = rng.uniform(0, 6.28)
        cx = (0.5 + 0.7 * math.sin(sec * 0.35 + ph)) * W / 4
        cy = (0.2 + 0.6 * math.sin(sec * 0.23 + ph * 2)) * H / 4
        r = (0.35 + 0.15 * math.sin(sec * 0.5 + k)) * W / 4
        g = np.exp(-((xx - cx) ** 2 + (yy - cy) ** 2) / (2 * r * r))
        acc += g[..., None] * np.array(c, np.float32) * (0.25 + 0.15 * math.sin(sec * 0.8 + ph))
    leak = cv2.resize(acc, (W, H))
    return 1 - (1 - x) * (1 - np.clip(leak, 0, 1))


def dust(x, i, rng):
    H, W = x.shape[:2]
    r = np.random.default_rng(i * 7919 + 3)
    y = x.copy()
    for _ in range(int(r.integers(2, 9))):
        cx, cy, rad = int(r.integers(0, W)), int(r.integers(0, H)), int(r.integers(1, 4))
        c = float(r.choice([0.08, 0.92]))
        cv2.circle(y, (cx, cy), rad, (c, c, c), -1, cv2.LINE_AA)
    if r.random() < 0.18:
        xx = int(r.integers(0, W))
        cv2.line(y, (xx, 0), (xx + int(r.integers(-20, 20)), H), (0.85, 0.85, 0.85), 1, cv2.LINE_AA)
    return y


def vhs(x, i, sec):
    H, W = x.shape[:2]
    ycc = cv2.cvtColor(x, cv2.COLOR_RGB2YCrCb)
    ycc[..., 1] = cv2.GaussianBlur(ycc[..., 1], (0, 0), sigmaX=4, sigmaY=0.5)
    ycc[..., 2] = cv2.GaussianBlur(ycc[..., 2], (0, 0), sigmaX=4, sigmaY=0.5)
    ycc[..., 1] = np.roll(ycc[..., 1], 3, axis=1)
    y = cv2.cvtColor(ycc, cv2.COLOR_YCrCb2RGB)
    rows = np.arange(H, dtype=np.float32)
    shift = (2.0 * np.sin(rows * 0.05 + sec * 11)).astype(np.float32)
    mx = (np.arange(W, dtype=np.float32)[None, :] + shift[:, None]).astype(np.float32)
    my = np.repeat(rows[:, None], W, axis=1)
    y = cv2.remap(y, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    noise = np.random.default_rng(i).normal(0, 0.03, (H, W, 1)).astype(np.float32)
    y = y * (0.9 + 0.1 * (np.arange(H) % 2)[:, None, None]) + noise
    band = int((sec * 140) % (H + 60)) - 30
    if 0 <= band < H - 6:
        y[band:band + 6] = np.clip(y[band:band + 6] * 1.3 + 0.08, 0, 1)
    return np.clip(y, 0, 1)


def glitch(x, i, seed):
    r = np.random.default_rng(seed * 1000 + i)
    if r.random() > 0.22:
        return x
    H, W = x.shape[:2]
    y = x.copy()
    for _ in range(int(r.integers(2, 7))):
        h = int(r.integers(H // 60, H // 10))
        y0 = int(r.integers(0, H - h))
        dx = int(r.integers(-W // 12, W // 12))
        y[y0:y0 + h] = np.roll(y[y0:y0 + h], dx, axis=1)
    s = int(r.integers(4, 14))
    y[..., 0] = np.roll(y[..., 0], s, axis=1)
    y[..., 2] = np.roll(y[..., 2], -s, axis=1)
    return y


def lidar(x, d, t):
    """A scanning plane sweeps from near to far; the scene shows as depth-coloured points behind it."""
    H, W = x.shape[:2]
    scan = 0.6 + t * 6.0
    pts = np.zeros_like(x)
    step = max(3, H // 180)
    yy, xx = np.mgrid[0:H:step, 0:W:step]
    dv = d[yy, xx]
    hue = np.clip(1 - (dv - 0.6) / 5.0, 0, 1)
    col = cv2.applyColorMap((hue * 255).astype(np.uint8), cv2.COLORMAP_TURBO)[..., ::-1].astype(np.float32) / 255
    vis = dv < scan
    pts[yy[vis], xx[vis]] = col[vis]
    pts = cv2.dilate(pts, np.ones((2, 2), np.uint8))
    line = np.exp(-((d - scan) / 0.08) ** 2)[..., None] * np.array([0.4, 1.0, 1.0], np.float32)
    behind = (d < scan)[..., None].astype(np.float32)
    base = x * (0.18 + 0.82 * (1 - behind))
    return np.clip(base + pts * 0.9 + line * 0.9, 0, 1)
