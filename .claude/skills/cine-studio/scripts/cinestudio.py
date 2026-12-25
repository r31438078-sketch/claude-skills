#!/usr/bin/env python3
"""cine-studio: cinematic camera moves, looks and effects from one photo, on the CPU, free.

  cinestudio.py presets [--group Zoom] [--json]       the camera moves
  cinestudio.py looks | effects                       colour looks and effects
  cinestudio.py suggest PHOTO                         moves that suit this photo
  cinestudio.py render PHOTO --preset dolly_in [--look cinematic --fx dust_motes --size 9:16 --out clip.mp4]
  cinestudio.py gallery PHOTO [--group Orbit | --presets a,b] [--out DIR]   try many moves; page + contact sheet
  cinestudio.py reel shots.json --out reel.mp4        several shots joined with transitions (and music)
  cinestudio.py prompt PRESET [--model hailuo|kling|ltx|wan|veo|seedance|nova|higgsfield|all] [--subject ...]
  cinestudio.py analyze PHOTO                         depth, cut-out and layers only
  cinestudio.py doctor | fetch-models | selftest
"""
import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import cs_presets as PR  # noqa: E402

CACHE = os.environ.get('CINE_STUDIO_CACHE', os.path.expanduser('~/.cache/cine-studio'))


def log(*a):
    print(*a, file=sys.stderr, flush=True)


# --------------------------------------------------------------------------------------------- scenes
def scene_dir_for(photo, max_side, outpaint, layers):
    h = hashlib.sha1()
    with open(photo, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    key = f'{h.hexdigest()[:16]}-{max_side}-{outpaint:g}-{layers}'
    return os.path.join(CACHE, 'scenes', key)


def get_scene(src, max_side=2048, outpaint=0.0, layers=3, matte='auto'):
    import cs_analyze
    if os.path.isdir(src) and os.path.exists(os.path.join(src, 'scene.json')):
        return cs_analyze.load(src)
    if not os.path.isfile(src):
        sys.exit(f'no such photo or scene folder: {src}')
    out = scene_dir_for(src, max_side, outpaint, layers)
    cs_analyze.analyze(src, out, max_side=max_side, layers=layers, matte=matte, outpaint=outpaint, log=log)
    return cs_analyze.load(out)


def default_out(src, preset, look=None, ext='.mp4'):
    base = os.path.splitext(os.path.basename(src.rstrip('/')))[0]
    return os.path.abspath(f'{base}_{preset}{"_" + look if look else ""}{ext}')


# --------------------------------------------------------------------------------------------- suggest
def suggest(scene, n=8):
    """Moves that suit this photo, best first, with the reason."""
    meta = scene['meta']
    names = meta['layers']
    faces = meta.get('faces') or []
    has_sub = 'subject' in names
    has_fg = 'foreground' in names
    w, h = meta['size']
    big_face = faces and faces[0]['box'][2] * faces[0]['box'][3] > 0.01 * w * h
    out = []
    if big_face:
        out += [('face_punch', 'a clear face: a slow push to a close-up'), ('eyes_in', 'a clear face: a dramatic push into the eyes'),
                ('shallow_push', 'portrait: shallow focus separates the face from the background'),
                ('crash_zoom_in', 'a clear face: a sudden reaction zoom')]
    if has_fg:
        out += [('push_through', 'something stands in front of the subject: fly past it'),
                ('rack_focus_front', 'foreground and subject at different depths: shift the focus')]
    if has_sub:
        out += [('dolly_in', 'a separated subject: classic push in with real parallax'),
                ('arc_right', 'a separated subject: curve around it'), ('dolly_zoom_out', 'subject against a deep background: vertigo'),
                ('crane_up', 'rise over the subject to show the place'), ('steadicam_push', 'an embodied walk toward the subject')]
    else:
        out += [('drift', 'no single subject: a slow sideways glide shows depth'), ('drone_rise', 'a landscape: slow rise'),
                ('aerial_pullback', 'a landscape: pull back for scale'), ('hyperlapse', 'a place: move through it in steps')]
    out += [('breathe', 'safe for any photo: an almost still, living frame'), ('handheld', 'documentary feel')]
    seen, res = set(), []
    for pid, why in out:
        if pid not in seen:
            seen.add(pid)
            res.append((pid, why))
    return res[:n]


# --------------------------------------------------------------------------------------------- commands
def cmd_presets(a):
    rows = [(pid, p) for pid, p in PR.PRESETS.items() if not a.group or p['group'].lower() == a.group.lower()]
    if a.json:
        print(json.dumps({pid: {k: p[k] for k in ('label', 'group', 'desc', 'use', 'dur')} for pid, p in rows}, indent=1))
        return
    for g in PR.GROUPS:
        items = [(pid, p) for pid, p in rows if p['group'] == g]
        if not items:
            continue
        print(f'\n{g}')
        for pid, p in items:
            print(f'  {pid:18s} {p["label"]:26s} {p["desc"]}')
    print(f'\n{len(rows)} moves. Each runs about its default length; --dur changes it, --intensity scales it.')


def cmd_looks(a):
    import cs_fx
    for k, v in cs_fx.LOOKS.items():
        extra = f"  (adds {', '.join(v['fx'])})" if v.get('fx') else ''
        print(f'  {k:15s} {v.get("desc", "")}{extra}')


def cmd_effects(a):
    import cs_fx
    for k, v in cs_fx.FX_INFO.items():
        print(f'  {k:15s} {v}')


def cmd_analyze(a):
    t0 = time.time()
    scene = get_scene(a.photo, a.max_side, a.outpaint, a.layers, a.matte)
    m = scene['meta']
    print(json.dumps({'scene': scene['dir'], 'layers': m['layers'], 'faces': len(m.get('faces') or []),
                      'subject': m.get('subject'), 'seconds': round(time.time() - t0, 1)}, indent=1))


def cmd_suggest(a):
    scene = get_scene(a.photo, a.max_side, a.outpaint, a.layers)
    for pid, why in suggest(scene):
        print(f'  {pid:18s} {why}')


def parse_target(t):
    if t and ',' in t:
        x, y = t.split(',')
        return [float(x), float(y)]
    return t


def cmd_render(a):
    import cs_render
    scene = get_scene(a.photo, a.max_side, a.outpaint, a.layers)
    preset = a.preset
    if preset == 'auto':
        preset = suggest(scene)[0][0]
        log(f'auto: {preset}')
    fx = [f for f in (a.fx or '').split(',') if f]
    out = a.out or default_out(a.photo, PR.find(preset), a.look)
    r = cs_render.render_shot(scene, preset, out, size=a.size, dur=a.dur, fps=a.fps, intensity=a.intensity, look=a.look,
                              fx=fx, target=parse_target(a.target), quality=a.quality, seed=a.seed, log=log,
                              max_crop=a.max_crop)
    print(json.dumps(r, indent=1))


def cmd_gallery(a):
    import cv2
    import numpy as np
    import cs_render
    scene = get_scene(a.photo, a.max_side, a.outpaint, a.layers)
    if a.presets:
        ids = [PR.find(x) for x in a.presets.split(',')]
    elif a.group:
        ids = [pid for pid, p in PR.PRESETS.items() if p['group'].lower() == a.group.lower()]
    else:
        ids = [pid for pid, _ in suggest(scene, n=12)]
    out = os.path.abspath(a.out or (os.path.splitext(os.path.basename(a.photo.rstrip('/')))[0] + '_gallery'))
    os.makedirs(out, exist_ok=True)
    cards, thumbs = [], []
    for pid in ids:
        f = os.path.join(out, f'{pid}.mp4')
        r = cs_render.render_shot(scene, pid, f, size=a.size, dur=a.dur, fps=a.fps, look=a.look, quality='final', log=log)
        cap = cv2.VideoCapture(f)
        n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        strip = []
        for k in range(4):
            cap.set(cv2.CAP_PROP_POS_FRAMES, int(k * (n - 1) / 3))
            ok, im = cap.read()
            if ok:
                strip.append(cv2.resize(im, (240, int(240 * im.shape[0] / im.shape[1]))))
        if strip:
            s = np.hstack(strip)
            cv2.putText(s, pid, (6, 18), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2, cv2.LINE_AA)
            cv2.putText(s, pid, (6, 18), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1, cv2.LINE_AA)
            thumbs.append(s)
        p = PR.PRESETS[pid]
        cards.append(f'<figure><video src="{pid}.mp4" muted loop playsinline autoplay preload="metadata"></video>'
                     f'<figcaption><b>{p["label"]}</b> <code>{pid}</code><br>{p["desc"]}<br><i>{p["use"]}</i></figcaption></figure>')
    if thumbs:
        w = max(t.shape[1] for t in thumbs)
        sheet = np.vstack([cv2.copyMakeBorder(t, 0, 4, 0, w - t.shape[1], cv2.BORDER_CONSTANT) for t in thumbs])
        cv2.imwrite(os.path.join(out, 'contact-sheet.jpg'), sheet, [cv2.IMWRITE_JPEG_QUALITY, 85])
    html = ('<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            '<title>cine-studio gallery</title><style>body{font:15px/1.45 system-ui,sans-serif;margin:16px;background:#101114;color:#e9e6df}'
            'main{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:14px}figure{margin:0}'
            'video{width:100%;border-radius:6px;background:#000}code{color:#c9a86a}i{color:#a7a39b}</style>'
            f'<h1>{len(cards)} moves</h1><main>{"".join(cards)}</main>')
    with open(os.path.join(out, 'index.html'), 'w') as f:
        f.write(html)
    print(json.dumps({'folder': out, 'page': os.path.join(out, 'index.html'), 'contact_sheet': os.path.join(out, 'contact-sheet.jpg'),
                      'clips': len(cards)}, indent=1))


XFADE = {'cut': None, 'crossfade': 'fade', 'dissolve': 'dissolve', 'flash': 'fadewhite', 'dip': 'fadeblack',
         'whip': 'smoothleft', 'whip_right': 'smoothright', 'zoom': 'zoomin', 'blur': 'hblur', 'wipe': 'wipeleft',
         'slide': 'slideleft', 'circle': 'circleopen', 'radial': 'radial', 'pixel': 'pixelize'}


def cmd_reel(a):
    """shots.json: {"size": "16:9", "look": "cinematic", "transition": "crossfade", "music": "song.mp3",
    "shots": [{"photo": "a.jpg", "preset": "dolly_in", "dur": 4, "fx": ["dust_motes"], "transition": "whip"}, ...]}"""
    import cs_render
    spec = json.load(open(a.spec))
    base = os.path.dirname(os.path.abspath(a.spec))
    size = spec.get('size', '16:9')
    fps = int(spec.get('fps', 30))
    tmp = os.path.abspath(a.out) + '.parts'
    os.makedirs(tmp, exist_ok=True)
    parts = []
    for i, s in enumerate(spec['shots']):
        photo = s['photo'] if os.path.isabs(s['photo']) else os.path.join(base, s['photo'])
        scene = get_scene(photo, a.max_side, s.get('outpaint', 0.0), a.layers)
        preset = s.get('preset', 'auto')
        if preset == 'auto':
            preset = suggest(scene)[0][0]
        f = os.path.join(tmp, f'{i:02d}_{PR.find(preset)}.mp4')
        r = cs_render.render_shot(scene, preset, f, size=size, dur=s.get('dur'), fps=fps, look=s.get('look', spec.get('look')),
                                  fx=s.get('fx', spec.get('fx', [])), intensity=s.get('intensity', 1.0), log=log)
        parts.append((f, r['seconds'], s.get('transition', spec.get('transition', 'crossfade'))))
    tdur = float(spec.get('transition_seconds', 0.5))
    inputs, filt, last, offset = [], [], '0:v', 0.0
    for i, (f, sec, _) in enumerate(parts):
        inputs += ['-i', f]
    for i in range(1, len(parts)):
        tr = XFADE.get(parts[i - 1][2], 'fade')
        offset += parts[i - 1][1] - (tdur if tr else 0)
        if tr:
            filt.append(f'[{last}][{i}:v]xfade=transition={tr}:duration={tdur}:offset={offset:.3f}[v{i}]')
        else:
            filt.append(f'[{last}][{i}:v]concat=n=2:v=1:a=0[v{i}]')
        last = f'v{i}'
    total = sum(p[1] for p in parts) - tdur * sum(1 for p in parts[:-1] if XFADE.get(p[2], 'fade'))
    cmd = ['ffmpeg', '-v', 'error', '-y'] + inputs
    music = spec.get('music')
    if music:
        music = music if os.path.isabs(music) else os.path.join(base, music)
        cmd += ['-i', music]
    fc = ';'.join(filt) if filt else '[0:v]null[v0]'
    vout = f'[{last}]' if filt else '[v0]'
    cmd += ['-filter_complex', fc + (f';[{len(parts)}:a]afade=t=out:st={max(0, total - 1.5):.2f}:d=1.5,loudnorm=I=-14:TP=-1.5:LRA=11[a]' if music else ''),
            '-map', vout] + (['-map', '[a]', '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', '-t', f'{total:.3f}'] if music else []) + \
        ['-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', os.path.abspath(a.out)]
    subprocess.run(cmd, check=True)
    if not a.keep_parts:
        shutil.rmtree(tmp, ignore_errors=True)
    print(json.dumps({'out': os.path.abspath(a.out), 'shots': len(parts), 'seconds': round(total, 2)}, indent=1))


def cmd_prompt(a):
    import cs_prompt
    kw = dict(subject=a.subject, action=a.action, scene=a.scene, style=a.style, intensity=a.intensity, duration=a.dur,
              aspect=a.aspect)
    if ',' in a.preset:
        print(json.dumps(cs_prompt.sequence(a.preset.split(','), model=a.model if a.model != 'all' else 'hailuo',
                                            subject=a.subject, scene=a.scene, style=a.style), indent=1))
        return
    res = cs_prompt.compile_all(a.preset, **kw) if a.model == 'all' else [cs_prompt.compile_prompt(a.preset, a.model, **kw)]
    if a.json:
        print(json.dumps(res, indent=1))
        return
    for r in res:
        print(f"\n[{r['model']}]  {r['prompt']}")
        if {k: v for k, v in r['params'].items() if k != 'aspect_ratio'}:
            print('  params:', json.dumps(r['params']))
        for n in r['notes']:
            print('  note:', n)


PIP_NAME = {'numpy': 'numpy', 'cv2': 'opencv-python-headless', 'onnxruntime': 'onnxruntime', 'PIL': 'pillow'}


def cmd_doctor(a):
    pip, apt = [], []
    for mod in ('numpy', 'cv2', 'onnxruntime', 'PIL'):
        try:
            m = __import__(mod)
            print(f'  ok   {mod} {getattr(m, "__version__", "")}')
        except Exception as e:  # noqa: BLE001
            pip.append(PIP_NAME[mod])
            print(f'  MISSING {mod}: {e}')
    for tool in ('ffmpeg', 'ffprobe'):
        print(f'  {"ok  " if shutil.which(tool) else "MISSING"} {tool}')
        if not shutil.which(tool) and 'ffmpeg' not in apt:
            apt.append('ffmpeg')
    ok = not pip and not apt
    import cs_models
    for name, state, size, licence, source in cs_models.status():
        print(f'  {"ok  " if state == "ready" else "later"} model {name}: {state}, {size}, {licence}')
    du = shutil.disk_usage(os.path.expanduser('~'))
    print(f'  disk free {du.free / 1e9:.1f} GB, CPUs {os.cpu_count()}, cache {CACHE}')
    fixes = ([f"python3 -m pip install {' '.join(pip)}"] if pip else []) + ([f"apt-get install -y {' '.join(apt)}"] if apt else [])
    print('ready' if ok else 'install what is missing: ' + '; '.join(fixes))


def cmd_fetch(a):
    import cs_models
    for name in cs_models.MODELS:
        log(f'{name}: {cs_models.path(name)}')


def synthetic_scene(W=640, H=400):
    """A drawn scene with depth, for testing without downloading models."""
    import numpy as np
    import cv2
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    sky = np.dstack([0.55 + 0.3 * yy / H, 0.7 + 0.2 * yy / H, 0.95 - 0.1 * yy / H])
    hills = (yy > H * 0.45 + 30 * np.sin(xx / 47.0)).astype(np.float32)[..., None]
    ground = np.dstack([0.25 + 0.1 * np.sin(xx / 9) * np.sin(yy / 7), 0.45 + 0.05 * np.sin(yy / 5), 0.2 + 0 * xx])
    bg = sky * (1 - hills) + ground * hills
    disp_bg = np.where(hills[..., 0] > 0, 0.15 + 0.5 * (yy - H * 0.45) / (H * 0.55), 0.0).clip(0, 1).astype(np.float32)
    a = np.zeros((H, W), np.float32)
    cv2.ellipse(a, (W // 2, int(H * 0.62)), (int(W * 0.08), int(H * 0.28)), 0, 0, 360, 1.0, -1)
    a = cv2.GaussianBlur(a, (5, 5), 0)
    fig = np.dstack([0.8 + 0 * xx, 0.3 + 0.1 * np.sin(yy / 6), 0.25 + 0 * xx]).astype(np.float32)
    disp_fig = np.full((H, W), 0.8, np.float32)
    comp = fig * a[..., None] + bg * (1 - a[..., None])
    meta = {'size': [W, H], 'pad': [0, 0], 'layers': ['subject', 'background'], 'faces': [],
            'subject': {'center': [W / 2, H * 0.62], 'box': [W * 0.42, H * 0.34, W * 0.16, H * 0.56], 'disp': 0.8}}
    layers = [{'name': 'subject', 'rgb': fig, 'alpha': a, 'disp': disp_fig},
              {'name': 'background', 'rgb': bg.astype(np.float32), 'alpha': np.ones((H, W), np.float32), 'disp': disp_bg}]
    return {'meta': meta, 'layers': layers, 'disp': np.maximum(disp_bg, disp_fig * (a > 0.5)), 'matte': a, 'dir': None,
            'composite': comp}


def cmd_selftest(a):
    import numpy as np
    import cv2
    import cs_render
    import cs_prompt
    # a temporary folder unless --out names one: run from inside a project or the skill, it must not leave clips there
    out = os.path.abspath(a.out) if a.out else tempfile.mkdtemp(prefix='cine-studio-selftest-')
    os.makedirs(out, exist_ok=True)
    scene = synthetic_scene()
    results = []
    for pid, look, fx in [('dolly_in', None, []), ('arc_left', 'cinematic', ['dust_motes']), ('crash_zoom_in', 'noir', []),
                          ('rack_focus_back', None, []), ('whip_pan_right', 'vhs', [])]:
        f = os.path.join(out, f'{pid}.mp4')
        r = cs_render.render_shot(scene, pid, f, size='320x200', dur=1.0, fps=24, look=look, fx=fx, log=lambda *x: None)
        cap = cv2.VideoCapture(f)
        n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        ok, im = cap.read()
        good = ok and n >= 20 and im is not None and float(im.std()) > 3
        results.append((pid, good, n))
        print(f'  {"ok  " if good else "FAIL"} {pid}: {n} frames')
    for m in cs_prompt.MODELS:
        r = cs_prompt.compile_prompt('dolly_in', m, subject='a hiker', scene='on a ridge')
        good = bool(r['prompt'])
        results.append((f'prompt {m}', good, 0))
    n_ok = sum(1 for r in results if r[1])
    print(f'{n_ok}/{len(results)} passed; clips in {out}')
    if n_ok != len(results):
        sys.exit(1)


def cmd_docs(a):
    """Write references/presets.md and references/effects.md from the code, so the docs never drift."""
    import cs_fx
    import cs_prompt
    ref = os.path.join(os.path.dirname(HERE), 'references')
    os.makedirs(ref, exist_ok=True)
    lines = ['# Camera moves', '',
             'Generated from `scripts/cs_presets.py` by `cinestudio.py docs`. Length is the default in seconds; '
             '`--dur` changes it and `--intensity` scales the move. The last columns give the same move for other '
             'tools: MiniMax Hailuo bracket commands, Kling `camera_control`, LTX preset, Wan LoRA, and the nearest '
             'motion preset by name in Higgsfield.', '']
    for g in PR.GROUPS:
        lines += [f'## {g}', '', '| Move | What it does | Use it for | s | Hailuo | Kling | LTX | Wan LoRA | Higgsfield |',
                  '|---|---|---|---|---|---|---|---|---|']
        for pid, p in PR.PRESETS.items():
            if p['group'] != g:
                continue
            kl = ', '.join(f'{k} {v}' for k, v in (p.get('kling') or {}).items()) or ('forward_up' if pid in cs_prompt.KLING_TYPES else '')
            wan = p.get('remade') or cs_prompt.WAN_EXTRA.get(pid) or ''
            lines.append(f"| `{pid}` {p['label']} | {p['desc']} | {p['use']} | {p['dur']:g} | "
                         f"{', '.join(p.get('hailuo') or [])} | {kl} | {p.get('ltx') or ''} | {wan} | {cs_prompt.HIGGSFIELD.get(pid, '')} |")
        lines.append('')
    lines += ['Aliases accepted by `--preset`: ' + ', '.join(f'"{k}"' for k in sorted(PR.ALIASES)) + '.', '']
    with open(os.path.join(ref, 'presets.md'), 'w') as f:
        f.write('\n'.join(lines))
    fx = ['# Looks and effects', '', 'Generated from `scripts/cs_fx.py` by `cinestudio.py docs`.', '',
          '## Looks (`--look`)', '', '| Look | What it does | Adds |', '|---|---|---|']
    for k, v in cs_fx.LOOKS.items():
        fx.append(f"| `{k}` | {v.get('desc', '')} | {', '.join(v.get('fx', []))} |")
    fx += ['', '## Effects (`--fx a,b,c`)', '', '| Effect | What it does |', '|---|---|']
    for k, v in cs_fx.FX_INFO.items():
        fx.append(f'| `{k}` | {v} |')
    fx += ['', 'Order of work on every frame: scene effects that know depth (fog, particles, light sweep, depth scan), '
           'then the lens (bloom, halation, chromatic aberration), then the grade, then the film stock (weave, flicker, '
           'dust, grain, tape), then the frame (flashes, letterbox). Particles are placed in 3D in front of the camera '
           'and hidden behind nearer parts of the scene, so snow falls behind a person and in front of the hills.', '']
    with open(os.path.join(ref, 'effects.md'), 'w') as f:
        f.write('\n'.join(fx))
    print(json.dumps({'presets.md': len(PR.PRESETS), 'effects.md': len(cs_fx.LOOKS) + len(cs_fx.FX_INFO)}))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)

    def scene_args(p):
        p.add_argument('--max-side', type=int, default=2048, help='analysis size of the photo (default 2048)')
        p.add_argument('--outpaint', type=float, default=0.0, help='extend the photo by this share on every side, for big moves')
        p.add_argument('--layers', type=int, default=3, choices=(2, 3), help='2: subject and background only; 3 (default): adds a foreground layer and a filled backdrop behind steps in depth')

    p = sub.add_parser('presets'); p.add_argument('--group'); p.add_argument('--json', action='store_true'); p.set_defaults(f=cmd_presets)
    p = sub.add_parser('looks'); p.set_defaults(f=cmd_looks)
    p = sub.add_parser('effects'); p.set_defaults(f=cmd_effects)
    p = sub.add_parser('analyze'); p.add_argument('photo'); scene_args(p); p.add_argument('--matte', default='auto'); p.set_defaults(f=cmd_analyze)
    p = sub.add_parser('suggest'); p.add_argument('photo'); scene_args(p); p.set_defaults(f=cmd_suggest)
    p = sub.add_parser('render'); p.add_argument('photo'); scene_args(p)
    p.add_argument('--preset', '-p', default='auto'); p.add_argument('--out', '-o'); p.add_argument('--size', default='auto',
                   help='16:9, 9:16, 1:1, 4:5, 21:9, 720p, 1080p, 4k or WxH; auto follows the photo')
    p.add_argument('--dur', type=float); p.add_argument('--fps', type=int, default=30); p.add_argument('--intensity', type=float, default=1.0)
    p.add_argument('--look'); p.add_argument('--fx', help='comma-separated effects'); p.add_argument('--target', help='subject, face, eyes, mouth, center or x,y (0..1)')
    p.add_argument('--quality', default='final', choices=['draft', 'final']); p.add_argument('--seed', type=int, default=7)
    p.add_argument('--max-crop', type=float, default=1.3, help='largest tightening allowed before the move is scaled down')
    p.set_defaults(f=cmd_render)
    p = sub.add_parser('gallery'); p.add_argument('photo'); scene_args(p); p.add_argument('--presets'); p.add_argument('--group')
    p.add_argument('--out'); p.add_argument('--size', default='640x360'); p.add_argument('--dur', type=float, default=3.0)
    p.add_argument('--fps', type=int, default=24); p.add_argument('--look'); p.set_defaults(f=cmd_gallery)
    p = sub.add_parser('reel'); p.add_argument('spec'); p.add_argument('--out', '-o', required=True); p.add_argument('--keep-parts', action='store_true')
    p.add_argument('--max-side', type=int, default=2048); p.add_argument('--layers', type=int, default=3, choices=(2, 3), help='2: subject and background only; 3 (default): adds a foreground layer and a filled backdrop behind steps in depth'); p.set_defaults(f=cmd_reel)
    p = sub.add_parser('prompt'); p.add_argument('preset'); p.add_argument('--model', default='all')
    for k in ('subject', 'action', 'scene', 'style'):
        p.add_argument('--' + k)
    p.add_argument('--intensity', type=float, default=1.0); p.add_argument('--dur', type=int); p.add_argument('--aspect', default='16:9')
    p.add_argument('--json', action='store_true'); p.set_defaults(f=cmd_prompt)
    p = sub.add_parser('doctor'); p.set_defaults(f=cmd_doctor)
    p = sub.add_parser('docs'); p.set_defaults(f=cmd_docs)
    p = sub.add_parser('fetch-models'); p.set_defaults(f=cmd_fetch)
    p = sub.add_parser('selftest'); p.add_argument('--out', help='folder for the test clips (default: a new temporary folder)'); p.set_defaults(f=cmd_selftest)
    a = ap.parse_args()
    try:
        a.f(a)
    except ModuleNotFoundError as e:
        if e.name not in PIP_NAME:
            raise
        sys.exit(f"cine-studio needs {e.name}, which is not installed: python3 -m pip install {PIP_NAME[e.name]}")


if __name__ == '__main__':
    main()
