"""Write a cine-studio camera move the way each generative video model expects it.

The same preset renders locally (free) and compiles to a prompt for a paid or open model, so a shot can be drafted
here and finished there with the same camera. Sources for every syntax are in references/model-prompting.md.
"""
import json

import cs_presets as PR

# MiniMax Hailuo / H3: camera commands in square brackets, typed exactly. Commas inside one bracket run together;
# separate brackets run in order. At most three in one bracket.
HAILUO_COMMANDS = {'Truck left', 'Truck right', 'Pan left', 'Pan right', 'Push in', 'Pull out', 'Pedestal up',
                   'Pedestal down', 'Tilt up', 'Tilt down', 'Zoom in', 'Zoom out', 'Shake', 'Tracking shot', 'Static shot'}

# Kling camera_control: one of these types; "simple" takes a config with exactly one non-zero field (-10..10).
# Kling names rotations the other way round from film: its "pan" turns up and down, its "tilt" turns left and right.
KLING_FIELDS = ('horizontal', 'vertical', 'pan', 'tilt', 'roll', 'zoom')
KLING_TYPES = {'hero_rise': 'forward_up'}

# Lightricks LTX-2 (19B) camera-control LoRAs, Apache-2.0 base weights licence on the model cards.
LTX_LORAS = {
    'dolly_in': 'Lightricks/LTX-2-19b-LoRA-Camera-Control-Dolly-In',
    'dolly_out': 'Lightricks/LTX-2-19b-LoRA-Camera-Control-Dolly-Out',
    'dolly_left': 'Lightricks/LTX-2-19b-LoRA-Camera-Control-Dolly-Left',
    'dolly_right': 'Lightricks/LTX-2-19b-LoRA-Camera-Control-Dolly-Right',
    'jib_up': 'Lightricks/LTX-2-19b-LoRA-Camera-Control-Jib-Up',
    'jib_down': 'Lightricks/LTX-2-19b-LoRA-Camera-Control-Jib-Down',
    'static': 'Lightricks/LTX-2-19b-LoRA-Camera-Control-Static',
}

# Remade-AI LoRAs for Wan2.1 14B (I2V 480p unless noted), Apache-2.0. Trigger phrases copied from each model card.
WAN_LORAS = {
    '360-Orbit': '0rb4it 360 degree orbit',
    'Arc_shot': '34Ar2c arc the camera moves in a smooth curve around',
    'Crane-down': 'cr4n3 crane down camera motion',
    'Crane_over_the_head': 'cr4n3 crane over the head movement',
    'Crane_up': 'cr4n3 crane up effect',
    'Crash-zoom-in': 'cr34sh crash zoom in effect',
    'Crash-zoom-out': 'cr34sh crash zoom out effect',
    'Dolly-Effect': 'd011Ye33ect dolly effect',
    'Car-chase': 'c4r ch4s3 car chase',
    'matrix-shot': 'b4ll3t t1m3 bullet time shot',
    'Hero-run': '4ct3ion Action Run',
    'Rotate': 'r0t4tion 360 degrees rotation',
    'Eye-Close-Up': '3y3_cl053 eye extreme close up',          # trained on Wan2.1 T2V 14B
    'Tiny-Planet-Fisheye': 'Little planet view fisheye lens',  # T2V
    'Ultra-Wide': 'u1tr4_w1d3, ultra wide angle shot',          # T2V
    'Vintage-VHS': 'vh5_c4m3r4 old VHS style',                  # T2V
    'Film-Noir': 'f11m_n01r film noir, black and white video',  # T2V
    'Squish': 'sq41sh squish effect', 'Inflate': 'infl4t3 inflates it', 'Cakeify': 'c4k3 cakeify it',
    'Explode': '3xp105ion huge explosion', 'Electrify': 'e13c7r1c electricity effect',
    'Robot-Face-Reveal': 'r8b8t1c robotic face reveal',
}
WAN_EXTRA = {'eyes_in': 'Eye-Close-Up', 'fisheye_push': 'Tiny-Planet-Fisheye'}
# LoRAs trained on Wan 2.1 text-to-video 14B (their model cards); the rest on image-to-video 14B 480p
WAN_T2V = {'Eye-Close-Up', 'Tiny-Planet-Fisheye', 'Ultra-Wide', 'Vintage-VHS', 'Film-Noir'}

# The nearest motion preset by name in Higgsfield's app, for people who use both (names as listed on its site).
HIGGSFIELD = {
    'static': 'Static', 'dolly_in': 'Dolly In', 'dolly_out': 'Dolly Out', 'dolly_in_fast': 'Super Dolly In',
    'dolly_out_fast': 'Super Dolly Out', 'double_dolly': 'Double Dolly', 'push_through': 'Through Object In',
    'pull_through': 'Through Object Out', 'truck_left': 'Dolly Left', 'truck_right': 'Dolly Right',
    'zoom_in': 'Zoom In', 'zoom_out': 'Zoom Out', 'crash_zoom_in': 'Crash Zoom In', 'crash_zoom_out': 'Crash Zoom Out',
    'snap_zoom': 'Rapid Zoom In', 'snap_zoom_out': 'Rapid Zoom Out', 'yoyo_zoom': 'YoYo Zoom',
    'dolly_zoom_in': 'Dolly Zoom In', 'dolly_zoom_out': 'Dolly Zoom Out', 'eyes_in': 'Eyes In', 'mouth_in': 'Mouth In',
    'pan_left': 'Pan Left', 'pan_right': 'Pan Right', 'tilt_up': 'Tilt up', 'tilt_down': 'Tilt Down',
    'whip_pan_left': 'Whip Pan', 'whip_pan_right': 'Whip Pan', 'dutch_in': 'Dutch Angle', 'crane_up': 'Crane Up',
    'crane_down': 'Crane Down', 'pedestal_up': 'Jib up', 'pedestal_down': 'Jib down', 'crane_over': 'Crane Over The Head',
    'hero_rise': 'Hero Cam', 'aerial_pullback': 'Aerial Pullback', 'incline': 'Incline', 'arc_left': 'Arc Left',
    'arc_right': 'Arc Right', 'orbit_swing': '360 Orbit', 'bullet_time': 'Bullet Time', 'turntable': 'Lazy Susan',
    'handheld': 'Handheld', 'body_cam': 'Snorricam', 'follow': 'Head Tracking', 'fpv_dive': 'FPV Drone',
    'fpv_flyby': 'FPV Drone', 'hyperlapse': 'Hyperlapse', 'road_rush': 'Road Rush', 'rack_focus_back': 'Focus Change',
    'rack_focus_front': 'Focus Change', 'fisheye_push': 'Fisheye', 'long_exposure': 'Low Shutter', 'wiggle': 'Wiggle',
}

# Shot size and lens wording per group, for models that read cinematography language (Veo, Seedance, Kling, Wan).
LENS = {'Still': '50mm lens', 'Dolly': '35mm lens', 'Zoom': 'zoom lens', 'Pan & tilt': '35mm lens', 'Crane': '24mm wide lens',
        'Orbit': '50mm lens', 'Handheld': '35mm lens', 'Drone': '16mm ultra-wide lens', 'Focus & lens': '85mm lens, shallow depth of field',
        'Creative': '35mm lens'}
SPEED = {'fast': ['dolly_in_fast', 'dolly_out_fast', 'crash_zoom_in', 'crash_zoom_out', 'snap_zoom', 'snap_zoom_out', 'whip_pan_left',
                  'whip_pan_right', 'eyes_in', 'mouth_in', 'fpv_dive', 'fpv_flyby', 'road_rush', 'yoyo_zoom', 'impact', 'shaky']}
STABLE = 'The subject keeps the same face, body and clothes throughout; lighting stays constant; no warping.'


def _sentence(*parts):
    """Each part as its own sentence: capital first letter, closing full stop."""
    out = []
    for part in parts:
        s = (part or '').strip()
        if not s:
            continue
        if not s.startswith('['):
            s = s[0].upper() + s[1:]
        if not s.endswith(('.', '!', '?', ']')):
            s += '.'
        out.append(s)
    return ' '.join(out)


def describe(pid, subject=None, action=None, scene=None):
    """Plain description of what is in front of the camera, from what the user gave."""
    if not (subject or action or scene):
        return ''
    sub = subject or 'the subject'
    bits = [sub[0].upper() + sub[1:]]
    if action:
        bits.append(action)
    if scene:
        bits.append(('in ' if not scene.lower().startswith(('in ', 'on ', 'at ', 'inside', 'under', 'by ')) else '') + scene)
    return _sentence(' '.join(bits))


def compile_prompt(preset, model='generic', subject=None, action=None, scene=None, style=None, intensity=1.0,
                   duration=None, aspect='16:9'):
    """One camera preset as a prompt (and parameters) for one model. Returns {model, prompt, params, notes}."""
    pid = PR.find(preset)
    p = PR.PRESETS[pid]
    what = describe(pid, subject, action, scene)
    cam = p.get('phrase', p['desc'])
    fast = pid in SPEED['fast']
    style_s = style or ''
    notes = []
    params = {}
    model = model.lower()
    if model in ('hailuo', 'minimax', 'minimax-h3', 'h3'):
        cmds = [c for c in (p.get('hailuo') or []) if c in HAILUO_COMMANDS][:3]
        if not cmds:
            cmds = ['Static shot'] if pid == 'static' else []
            notes.append('Hailuo has no bracket command for this move; it is described in words instead.')
        if p.get('hailuo_seq') or pid == 'yoyo_zoom':
            bracket = ' '.join(f'[{c}]' for c in cmds)
        else:
            bracket = f"[{', '.join(cmds)}]" if cmds else ''
        prompt = _sentence(what, bracket, cam, style_s, STABLE)
        notes.append('Type the bracket commands exactly; commas inside one bracket move together, separate brackets '
                     'run in order; at most three in a bracket.')
        if fast:
            notes.append('Fast camera work can distort faces; keep the face large and well lit in the start frame.')
    elif model == 'kling':
        cfg = dict(p.get('kling') or {})
        ktype = KLING_TYPES.get(pid)
        if ktype:
            params['camera_control'] = {'type': ktype}
        elif cfg:
            key = max(cfg, key=lambda k: abs(cfg[k]))
            val = int(max(-10, min(10, round(cfg[key] * intensity)))) or (1 if cfg[key] > 0 else -1)
            conf = {k: 0 for k in KLING_FIELDS}
            conf[key] = val
            params['camera_control'] = {'type': 'simple', 'config': conf}
            if len(cfg) > 1:
                notes.append('Kling simple mode takes one movement; the other part of this move is described in the prompt.')
        else:
            notes.append('No Kling camera_control equivalent; the move is described in the prompt only.')
        prompt = _sentence(what, cam + ', ' + LENS.get(p['group'], '50mm lens'), style_s, STABLE)
        notes.append("Kling's 'pan' turns the camera up or down and its 'tilt' turns it left or right; negative zoom narrows the view.")
    elif model == 'ltx':
        ltx = p.get('ltx')
        if ltx:
            params['camera_movement'] = ltx
            if ltx in LTX_LORAS:
                params['lora'] = LTX_LORAS[ltx]
        else:
            notes.append('LTX has no preset or camera LoRA for this move (none for orbits); it is described in words.')
        prompt = _sentence(cam, what, style_s)
    elif model in ('wan', 'wan2.1', 'wan2.2'):
        lora = p.get('remade') or WAN_EXTRA.get(pid)
        trig = WAN_LORAS.get(lora) if lora else None
        if trig:
            params['lora'] = 'Remade-AI/' + lora
            params['base_model'] = 'Wan-AI/Wan2.1-T2V-14B' if lora in WAN_T2V else 'Wan-AI/Wan2.1-I2V-14B-480P'
            lead = trig + (' the subject' if trig.endswith(' around') else '')
            # the trigger phrase is typed exactly as trained: no capital letter added
            prompt = lead + ('' if lead.endswith(('.', '!', '?')) else '.') + ' ' + _sentence(what, cam, style_s)
            notes.append('Start the prompt with the trigger phrase, exactly as written, and repeat it where the move happens.')
            if lora in WAN_T2V:
                notes.append('This LoRA was trained on Wan 2.1 text-to-video: it makes the clip from the words, '
                             'not from a photo.')
        else:
            prompt = _sentence(what, cam, style_s)
    elif model == 'veo':
        prompt = _sentence(f"{cam}, {LENS.get(p['group'], '50mm lens')}", what, style_s)
        notes.append('Veo also reads sound: add a line such as "Ambient sound: wind and distant birds" if the clip needs it.')
    elif model in ('seedance', 'seedance-2', 'seedance-2.5'):
        prompt = _sentence(what, cam, style_s, STABLE)
        notes.append('For a Seedance 2.5 prompt in full, pass this through the sd25-pe skill.')
    elif model == 'nova':
        kw = p.get('nova')
        prompt = _sentence(kw or cam, what, style_s)
        notes.append('Nova Reel reads camera keywords best at the start or end of the prompt; here they lead.')
    elif model == 'higgsfield':
        params['motion'] = HIGGSFIELD.get(pid)
        if params['motion']:
            prompt = _sentence(what, style_s)
        else:
            prompt = _sentence(what, cam, style_s)
            notes.append('No Higgsfield motion preset matches this move by name; the move is described in words.')
    else:
        model = 'generic'
        prompt = _sentence(what, cam, style_s)
    if duration:
        params['duration'] = duration
    params['aspect_ratio'] = aspect
    return {'model': model, 'preset': pid, 'prompt': ' '.join(prompt.split()), 'params': params, 'notes': notes}


MODELS = ['generic', 'hailuo', 'kling', 'ltx', 'wan', 'veo', 'seedance', 'nova', 'higgsfield']


def compile_all(preset, **kw):
    return [compile_prompt(preset, m, **kw) for m in MODELS]


def sequence(presets, model='hailuo', subject=None, scene=None, style=None):
    """Several moves in one clip, in order (Hailuo brackets run in order; other models get 'then ...')."""
    pids = [PR.find(x) for x in presets]
    what = describe(pids[0], subject, None, scene)
    if model in ('hailuo', 'minimax', 'h3'):
        brackets = []
        for pid in pids[:3]:
            cmds = [c for c in (PR.PRESETS[pid].get('hailuo') or []) if c in HAILUO_COMMANDS][:3]
            if cmds:
                brackets.append(f"[{', '.join(cmds)}]")
        text = _sentence(what, ' '.join(brackets), style, STABLE)
    else:
        phrases = [PR.PRESETS[pid].get('phrase', PR.PRESETS[pid]['desc']) for pid in pids]
        text = _sentence(what, phrases[0] + ''.join(', then ' + ph for ph in phrases[1:]), style)
    return {'model': model, 'presets': pids, 'prompt': ' '.join(text.split())}


if __name__ == '__main__':
    print(json.dumps(compile_all('arc_left', subject='a woman in a red life jacket', action='paddles a canoe',
                                 scene='a turquoise mountain lake at dusk', style='cinematic, natural colour'), indent=1))
