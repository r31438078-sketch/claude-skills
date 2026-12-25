"""Render a camera preset through a layered scene: plan the camera, keep the frame inside the photo, add motion
blur and depth of field, apply looks and effects, and encode with ffmpeg."""
import math
import os
import subprocess
import time

import cv2
import numpy as np

import cs_camera
import cs_fx
import cs_presets as PR


# ------------------------------------------------------------------------------------------- smooth noise
def _noise(seed, t, freqs=(0.37, 0.71, 1.13, 1.91), amps=(1.0, 0.6, 0.35, 0.2)):
    rng = np.random.default_rng(seed)
    ph = rng.uniform(0, 2 * math.pi, len(freqs))
    return sum(a * math.sin(2 * math.pi * f * t + p) for f, a, p in zip(freqs, amps, ph)) / 1.5


def parse_size(size, photo_wh=None):
    presets = {'16:9': (1920, 1080), '9:16': (1080, 1920), '1:1': (1080, 1080), '4:5': (1080, 1350), '21:9': (2560, 1080),
               '4:3': (1440, 1080), '720p': (1280, 720), '1080p': (1920, 1080), '4k': (3840, 2160), 'vertical': (1080, 1920)}
    if size in presets:
        return presets[size]
    if size in (None, '', 'auto') and photo_wh:
        w, h = photo_wh
        return (1080, 1350) if h > w * 1.1 else (1920, 1080)
    w, h = size.lower().split('x')
    return int(w) // 2 * 2, int(h) // 2 * 2


class Shot:
    """A planned camera move through one scene."""

    def __init__(self, scene, preset, W, H, dur=None, fps=30, intensity=1.0, target=None, aperture=None, focus=None,
                 seed=7, fit=True, log=print, max_crop=1.3):
        self.s3d = cs_camera.Scene3D(scene)
        self.pid = PR.find(preset)
        self.p = dict(PR.PRESETS[self.pid])
        self.W, self.H, self.fps = W, H, fps
        self.dur = float(dur or self.p['dur'])
        self.n = max(2, int(round(self.dur * fps)))
        self.k = float(intensity)
        self.max_crop = float(max_crop)
        self.seed = seed
        self.log = log
        s3 = self.s3d
        self.zs = s3.z_subject
        # ---- what the camera aims at
        want = target or self.p.get('target', 'subject')
        face = s3.faces[0] if s3.faces else None
        if want in ('eyes', 'mouth', 'face') and face is None:
            log('  no face found: aiming at the subject instead')
            want = 'subject'
        if want == 'eyes':
            px = [(face['eye_l'][0] + face['eye_r'][0]) / 2, (face['eye_l'][1] + face['eye_r'][1]) / 2]
        elif want == 'mouth':
            px = face['mouth']
        elif want == 'face':
            b = face['box']
            px = [b[0] + b[2] / 2, b[1] + b[3] * 0.45]
        elif want == 'center':
            px = [s3.cx0, s3.cy0]
        elif isinstance(want, (list, tuple)):
            px = [float(want[0]) * s3.photo_box[2] + s3.photo_box[0], float(want[1]) * s3.photo_box[3] + s3.photo_box[1]]
        else:
            px = s3.attention_px
        self.target_px = px
        self.P_target = s3.point_at(px[0], px[1])
        self.P_subject = s3.point_at(*s3.subject_px, z=s3.z_subject)
        self.f_base = s3.f0 * max(W / s3.photo_box[2], H / s3.photo_box[3])
        self.d_ref = float(np.linalg.norm(self.P_subject))
        self.aim(1.0)
        self.z_fit = 1.0
        self.allow_border = bool(self.p.get('whip'))
        if fit:
            self.fit()

    # ------------------------------------------------------------------------------------ base framing
    def aim(self, z):
        """Point the camera for a window z times tighter than the photo cover: centred on the subject where there is
        room; a subject too big for the window keeps its point of attention (a face, a head) in the upper part."""
        s3 = self.s3d
        pw, ph, ow, oh = s3.photo_box
        vw, vh = self.W * s3.f0 / (self.f_base * z), self.H * s3.f0 / (self.f_base * z)
        (ax, ay), (sx, sy) = s3.attention_px, s3.subject_px
        box = s3.subject_box
        cx = ax if box and box[2] > 0.8 * vw else sx
        cy = min(sy, ay + 0.14 * vh)
        fx = np.clip(cx, pw + vw / 2, pw + ow - vw / 2) if ow > vw + 1 else pw + ow / 2
        fy = np.clip(cy, ph + vh / 2, ph + oh - vh / 2) if oh > vh + 1 else ph + oh / 2
        self.aim_at = (float(fx), float(fy), z)
        self.P_frame = s3.point_at(fx, fy, z=s3.z_subject)
        self.yaw0, self.pitch0 = cs_camera.look_angles(np.zeros(3), self.P_frame)
        self.R0 = cs_camera.rot_from(self.yaw0, self.pitch0, 0)
        q = self.R0.T @ self.P_subject
        self.off_subject = (float(q[0] / q[2]), float(q[1] / q[2]))
        q = self.R0.T @ self.P_target
        self.off_target = (float(q[0] / q[2]), float(q[1] / q[2]))

    def attention_in_window(self, z):
        """Where the point of attention sits in the resting window at z (0-1 across, 0-1 down)."""
        s3 = self.s3d
        fx, fy, _ = self.aim_at
        vw, vh = self.W * s3.f0 / (self.f_base * z), self.H * s3.f0 / (self.f_base * z)
        ax, ay = s3.attention_px
        return (ax - fx) / vw + 0.5, (ay - fy) / vh + 0.5

    # ------------------------------------------------------------------------------------ camera at time t
    def tracks_at(self, t):
        p, k = self.p, self.k
        ramp = PR.TIME_RAMPS.get(p.get('time', 'none'))
        u = ramp(t) if ramp else t
        tr = p['tracks']
        g = lambda name, d=0.0: (PR.sample(tr.get(name), u) if tr.get(name) else d)
        v = {'x': g('x') * k, 'y': g('y') * k, 'z': g('z') * k, 'yaw': g('yaw') * k, 'pitch': g('pitch') * k,
             'roll': g('roll') * (k if abs(g('roll')) < 90 else 1), 'aim': g('aim'), 'u': u}
        z = g('zoom', 1.0)
        v['zoom'] = 1 + (z - 1) * k
        v['focus'] = g('focus', 1.0)
        return v

    def camera(self, t, fit=None, part='main'):
        s3, v = self.s3d, self.tracks_at(t)
        p = self.p
        C = self.R0 @ np.array([v['x'], v['y'], v['z']]) * self.zs
        if p.get('wiggle'):
            ph = int(t * self.dur * 9) % 4  # about 9 viewpoint changes a second: left, centre, right, centre
            C = self.R0 @ np.array([[-1, 0, 1, 0][ph] * 0.035 * self.k, 0, 0]) * self.zs
        rig = p.get('rig')
        if rig and part == 'world':
            drift = p.get('rig_drift', 0.0) * self.k
            C = C + self.R0 @ np.array([(t - 0.5) * 2 * drift, 0, 0]) * self.zs
        if p.get('look') or p.get('wiggle'):
            if p.get('target', 'subject') == 'subject':
                yaw, pitch = cs_camera.look_angles(C, self.P_subject, off=self.off_subject)
            else:
                yaw, pitch = cs_camera.look_angles(C, self.P_target, off=self.off_target)
        else:
            yaw, pitch = self.yaw0, self.pitch0
        if v['aim']:
            ya, pa = cs_camera.look_angles(C, self.P_target)
            yaw += (ya - yaw) * v['aim']
            pitch += (pa - pitch) * v['aim']
        yaw += v['yaw']
        pitch += v['pitch']
        roll = v['roll']
        sh = p.get('shake', 0.0) * self.k
        tt = t * self.dur
        if sh and not (rig and part == 'subject'):
            yaw += sh * 0.6 * _noise(self.seed, tt)
            pitch += sh * 0.5 * _noise(self.seed + 1, tt)
            roll += sh * 0.35 * _noise(self.seed + 2, tt)
            if p.get('bob'):
                pitch += sh * 0.6 * math.sin(2 * math.pi * 1.8 * tt)
                C = C + self.R0 @ np.array([0, 0.004 * math.sin(2 * math.pi * 1.8 * tt + 0.6), 0]) * self.zs
        imp = p.get('impact')
        if imp is not None and t >= imp:
            e = (t - imp) * self.dur
            a = 1.4 * math.exp(-e * 5.5) * self.k
            yaw += a * math.sin(2 * math.pi * 9 * e)
            pitch += a * 0.8 * math.sin(2 * math.pi * 11 * e + 1.3)
            roll += a * 0.5 * math.sin(2 * math.pi * 7 * e + 0.4)
        zoom = v['zoom']
        if p.get('vertigo'):
            d = float(np.linalg.norm(self.P_subject - C))
            zoom *= d / self.d_ref
        f = self.f_base * zoom * (self.z_fit if fit is None else fit)
        return {'C': C, 'M': cs_camera.rot_from(yaw, pitch, roll), 'f': f, 'off': (0.0, 0.0), 'zs': self.zs,
                'focus': v['focus'] * self.d_ref}

    # ------------------------------------------------------------------------------------ keep inside the photo
    def worst_coverage(self, z, ts=None):
        """Largest share of the frame, over the shot, where the photo runs out (quarter-size check)."""
        ts = np.linspace(0, 1, 9) if ts is None else ts
        W, H = max(64, self.W // 4), max(36, self.H // 4)
        m = 0.0
        for t in ts:
            if self.p.get('rig'):
                cam = self.camera(t, fit=z, part='world')
                cs = self.camera(t, fit=z, part='subject')
                cams = {'subject': dict(cs, f=cs['f'] / 4), 'foreground': dict(cs, f=cs['f'] / 4)}
            else:
                cam, cams = self.camera(t, fit=z), None
            m = max(m, self.s3d.coverage(dict(cam, f=cam['f'] / 4), W, H, cams=cams))
            if m > 0.001:
                break
        return m

    def needed_fit(self, hi=2.4):
        if self.worst_coverage(1.0) <= 0.001:
            return 1.0
        if self.worst_coverage(hi) > 0.001:
            return None
        lo = 1.0
        for _ in range(8):
            mid = (lo + hi) / 2
            if self.worst_coverage(mid) <= 0.001:
                hi = mid
            else:
                lo = mid
        return hi * 1.01

    def fit(self):
        """Keep every frame inside the photo: frame tighter if needed, and if the move would need more than
        max_crop, scale the move down (to no less than 40 percent of it) so the picture stays sharp."""
        if self.allow_border:
            return
        k0 = self.k
        for f in (1.0, 0.85, 0.7, 0.55, 0.4):
            self.k = k0 * f
            z = self.needed_fit()
            if z is not None and (z <= self.max_crop or f == 0.4):
                break
        if z is None:
            z = 2.4
            self.log('  the move needs more picture than the photo has; some edge is repeated (try --outpaint 0.12)')
        self.z_fit = z
        # Framing chosen for the full window can leave a face or head out of a window made much tighter: a vertical
        # shot from a landscape photo sees the photo's full height, so it is centred, and the fit then zooms round
        # that centre. Aim again for the tighter window when the point of attention is leaving the picture (the fit
        # may then get up to a quarter tighter) or sits close to its edge (only if it costs little), then find the
        # fit again; keep the last framing that shows no edge, or the first one.
        z0, good = self.z_fit, (self.aim_at, self.z_fit)
        rx, ry = self.attention_in_window(z0)
        out = not (0.05 <= rx <= 0.95 and 0.05 <= ry <= 0.92)
        near = not (0.1 <= rx <= 0.9 and 0.1 <= ry <= 0.85)
        if z0 > 1.02 and (out or near):
            cap = z0 * (1.25 if out else 1.08) + 0.05
            for _ in range(3):
                self.aim(self.z_fit)
                z2 = self.needed_fit()
                if z2 is None or z2 > cap:
                    break
                good = (self.aim_at, z2)
                settled = abs(z2 - self.z_fit) < 0.02
                self.z_fit = z2
                rx, ry = self.attention_in_window(z2)
                if settled or (0.1 <= rx <= 0.9 and 0.1 <= ry <= 0.85):
                    break
        if (self.aim_at, self.z_fit) != good:
            self.aim(good[0][2])
            self.z_fit = good[1]
        if self.k < k0 * 0.999:
            self.log(f'  move scaled to {self.k / k0:.0%} so it fits the photo (use --outpaint for the full move)')
        if self.z_fit > 1.02:
            self.log(f'  framed {self.z_fit:.2f}x tighter so no edge of the photo shows')

    # ------------------------------------------------------------------------------------ frames
    def subframes(self, t):
        """How many sub-frames a frame needs for its motion blur, from how far the picture moves within it."""
        sh = self.p.get('shutter', 0.5)
        dt = sh / max(1, self.n - 1)
        c0, c1 = self.camera(max(0, t - dt / 2)), self.camera(min(1, t + dt / 2))
        L = self.s3d.layers[0]
        W, H = self.W // 4, self.H // 4
        a = self.s3d.maps(dict(c0, f=c0['f'] / 4), W, H, L, iters=3)
        b = self.s3d.maps(dict(c1, f=c1['f'] / 4), W, H, L, iters=3)
        ok = (a[0] > -1e3) & (b[0] > -1e3)
        if not ok.any():
            return 1, dt
        d = np.hypot((a[0] - b[0])[ok], (a[1] - b[1])[ok]) * (self.f_base * self.z_fit / self.s3d.f0)
        move = float(np.percentile(d, 95))
        return int(np.clip(math.ceil(move / 2.0), 1, 32)), dt

    def frame(self, i, dof=None):
        t = i / (self.n - 1)
        S, dt = self.subframes(t) if self.p.get('shutter', 0.5) > 0 else (1, 0)
        acc, depth = None, None
        for k in range(S):
            tk = float(np.clip(t + ((k + 0.5) / S - 0.5) * dt, 0, 1)) if S > 1 else t
            img, dep = self.render_at(tk, dof)
            acc = img if acc is None else acc + img
            if depth is None:
                depth = dep
        return acc / S, depth

    def render_at(self, t, dof=None):
        p = self.p
        cams = None
        if p.get('rig'):
            cw, cs = self.camera(t, part='world'), self.camera(t, part='subject')
            cams = {'subject': cs, 'foreground': cs}
            cam = cw
        else:
            cam = self.camera(t)
        if p.get('levitate'):
            lift = p['levitate'] * self.k * PR.EASES['smooth'](min(1, t * 1.3)) * self.zs
            cs = dict(cam, C=cam['C'] + np.array([0, lift, 0]) + 0.004 * self.zs * np.array([0, math.sin(t * 9), 0]))
            cams = {'subject': cs}
        if dof is None and (p.get('aperture') or p.get('focus_on') or p.get('tiltshift')):
            dof = {'aperture': p.get('aperture', 0.5), 'tiltshift': p.get('tiltshift', False)}
        img, depth = self.s3d.render(cam, self.W, self.H, want_depth=True, cams=cams, dof=dof,
                                     near_fade=p.get('near_fade', (0.08, 0.35)))
        if p.get('levitate'):
            img = cs_fx.levitate_shadow(img, self, t)
        return img, depth


# --------------------------------------------------------------------------------------------- encode
class Encoder:
    def __init__(self, out, W, H, fps, crf=17, preset='medium'):
        self.out = out
        os.makedirs(os.path.dirname(os.path.abspath(out)) or '.', exist_ok=True)
        self.p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                                   '-r', str(fps), '-i', '-', '-c:v', 'libx264', '-preset', preset, '-crf', str(crf),
                                   '-pix_fmt', 'yuv420p', '-movflags', '+faststart', '-tag:v', 'avc1', out],
                                  stdin=subprocess.PIPE)

    def write(self, rgb):
        self.p.stdin.write(np.ascontiguousarray(rgb).tobytes())

    def close(self):
        self.p.stdin.close()
        if self.p.wait():
            raise RuntimeError('ffmpeg failed while encoding ' + self.out)


def to8(img):
    return (np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8)


def render_shot(scene, preset, out, size='16:9', dur=None, fps=30, intensity=1.0, look=None, fx=(), target=None,
                quality='final', seed=7, log=print, frames_dir=None, encoder=None, fx_opts=None, max_crop=1.3):
    """Render one preset to an MP4 (or into an open encoder). Returns a small report."""
    t0 = time.time()
    W, H = parse_size(size, scene['meta']['size'])
    if quality == 'draft':
        W, H = W // 2 // 2 * 2, H // 2 // 2 * 2
    shot = Shot(scene, preset, W, H, dur=dur, fps=fps, intensity=intensity, target=target, seed=seed, log=log,
                max_crop=max_crop)
    fx = list(fx or []) + [f for f in shot.p.get('fx', []) if f not in (fx or [])]
    lens = shot.p.get('lens')
    chain = cs_fx.Chain(look=look, fx=fx, W=W, H=H, fps=fps, n=shot.n, shot=shot, seed=seed, opts=fx_opts or {})
    enc = encoder or Encoder(out, W, H, fps, crf=17 if quality != 'draft' else 22,
                             preset='medium' if quality != 'draft' else 'veryfast')
    poster = None
    for i in range(shot.n):
        img, depth = shot.frame(i)
        if lens == 'fisheye':
            img = cs_fx.fisheye(img, 0.55 * min(1.5, shot.k))
        img = chain.apply(img, depth, i)
        if shot.p.get('tiltshift'):
            img = cs_fx.saturate(img, 1.35)
        u8 = to8(img)
        enc.write(u8)
        if i == shot.n // 2:
            poster = u8
        if frames_dir and i % max(1, shot.n // 8) == 0:
            cv2.imwrite(os.path.join(frames_dir, f'{preset}_{i:04d}.jpg'), cv2.cvtColor(u8, cv2.COLOR_RGB2BGR))
    if encoder is None:
        enc.close()
        if poster is not None:
            cv2.imwrite(os.path.splitext(out)[0] + '.jpg', cv2.cvtColor(poster, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 90])
    took = time.time() - t0
    log(f'  {preset}: {shot.n} frames {W}x{H} in {took:.0f}s ({took / shot.n:.2f}s a frame), fit {shot.z_fit:.2f}')
    return {'preset': shot.pid, 'frames': shot.n, 'size': [W, H], 'fps': fps, 'seconds': shot.n / fps, 'fit': shot.z_fit,
            'render_seconds': round(took, 1), 'out': out}
