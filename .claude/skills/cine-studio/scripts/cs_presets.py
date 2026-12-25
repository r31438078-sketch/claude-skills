"""The camera preset library: every move as keyframed tracks, with what it does, when to use it, and how to ask
a generative video model for the same move.

Tracks (all optional), sampled at t in [0, 1]:
  x, y, z      camera position, in multiples of the subject's distance (x right, y down, z forward)
  yaw, pitch, roll   degrees added to the aim (yaw > 0 looks right, pitch > 0 looks up, roll > 0 clockwise)
  zoom         focal length multiplier (1 = the starting framing; 2 = twice as tight)
  aim          0..1, how far the aim turns from the starting framing to the target (face, eyes, subject)
  focus        focus distance as a multiple of the subject's distance; aperture 0..1 sets how blurred the rest is
Flags: look (keep the target centred while moving), vertigo (zoom against the dolly so the subject keeps its size),
shake (handheld amplitude, degrees), shutter (fraction of a frame the virtual shutter stays open), target
('subject', 'face', 'eyes', 'mouth', 'center'), time (speed ramp), fx (effects that belong to the move).
"""
import math

EASES = {
    'linear': lambda t: t,
    'smooth': lambda t: t * t * (3 - 2 * t),
    'smoother': lambda t: t * t * t * (t * (t * 6 - 15) + 10),
    'in': lambda t: t * t,
    'out': lambda t: 1 - (1 - t) * (1 - t),
    'in3': lambda t: t ** 3,
    'out3': lambda t: 1 - (1 - t) ** 3,
    'expo_in': lambda t: 0.0 if t <= 0 else 2 ** (10 * t - 10),
    'expo_out': lambda t: 1.0 if t >= 1 else 1 - 2 ** (-10 * t),
    'back': lambda t: 1 + 2.2 * (t - 1) ** 3 + 1.2 * (t - 1) ** 2,
    'hold': lambda t: 0.0,
    'cruise': lambda t: 0.82 * t + 0.18 * (t * t * (3 - 2 * t)),  # mostly constant speed, soft start and stop
}

TIME_RAMPS = {
    'none': None,
    # fast - slow - fast, as in a bullet-time move
    'bullet': lambda t: 0.5 + 0.5 * math.copysign(abs(2 * t - 1) ** 2.4, 2 * t - 1),
    # slow start that accelerates
    'accelerate': lambda t: t ** 1.8,
    'decelerate': lambda t: 1 - (1 - t) ** 1.8,
    # steps of motion with tiny holds between, for a hyperlapse feel
    'steps': lambda t: (math.floor(t * 12) + EASES['smooth'](min(1.0, (t * 12 % 1) * 1.6))) / 12,
}


def K(*pts):
    """Keyframes: K((t, v), (t, v, ease), ...). The ease applies from that key to the next."""
    return [tuple(p) for p in pts]


def P(label, group, desc, use, tracks, dur=5.0, **kw):
    d = dict(label=label, group=group, desc=desc, use=use, tracks=tracks, dur=dur)
    d.update(kw)
    return d


S = 'smooth'
PRESETS = {
    # ------------------------------------------------------------------------------------------------ still
    'static': P('Static', 'Still', 'Locked-off camera; only the effects move.',
                'Let a look, particles or light carry the shot; product and portrait holds.',
                {}, dur=4, phrase='static locked-off shot, the camera does not move', hailuo=['Static shot'],
                ltx='static', nova='static shot', kling=None),
    'breathe': P('Breathing hold', 'Still', 'An almost still frame with a slow 4 percent push and a hint of drift.',
                 'Calm openers, quotes and titles over a photo; feels alive without calling attention to the camera.',
                 {'z': K((0, 0, 'cruise'), (1, 0.05)), 'x': K((0, -0.008, S), (1, 0.008))}, dur=6,
                 phrase='a barely perceptible slow push in, almost static', hailuo=['Push in'], ltx='dolly_in'),
    'drift': P('Parallax drift', 'Still', 'Slow sideways glide that shows depth: near things slide past far ones.',
               'The safest way to make any photo feel three-dimensional; B-roll, travel, memories.',
               {'x': K((0, -0.06, 'cruise'), (1, 0.06)), 'z': K((0, 0, 'cruise'), (1, 0.03))}, dur=6,
               phrase='slow lateral tracking shot gliding sideways with gentle parallax', hailuo=['Truck right'],
               kling={'horizontal': 3}, ltx='dolly_right', nova='truck right'),
    # ------------------------------------------------------------------------------------------------ dolly
    'dolly_in': P('Dolly in', 'Dolly', 'The camera travels toward the subject; the subject grows faster than the background.',
                  'Openers and moments of realisation; draws the viewer into the subject. A physical move, not a zoom.',
                  {'z': K((0, 0, S), (1, 0.28))}, phrase='smooth dolly in toward the subject', hailuo=['Push in'],
                  kling={'zoom': -5}, ltx='dolly_in', nova='dolly in'),
    'dolly_out': P('Dolly out', 'Dolly', 'The camera backs away, revealing more of the place around the subject.',
                   'Endings and reveals; shows where the subject is, isolation or scale.',
                   {'z': K((0, 0.24, S), (1, -0.1))}, phrase='smooth dolly out pulling away from the subject',
                   hailuo=['Pull out'], kling={'zoom': 5}, ltx='dolly_out', nova='dolly out'),
    'dolly_in_fast': P('Super dolly in', 'Dolly', 'A long, fast push that rushes at the subject and eases to a stop.',
                       'Energy and urgency; music-video and trailer beats.',
                       {'z': K((0, 0, 'in3'), (0.75, 0.42, 'out'), (1, 0.48))}, dur=3.5, shutter=0.6,
                       phrase='fast aggressive push in rushing toward the subject', hailuo=['Push in'], kling={'zoom': -9},
                       ltx='dolly_in'),
    'dolly_out_fast': P('Super dolly out', 'Dolly', 'A fast pull back that snaps away from the subject.',
                        'Sudden isolation or a punchy ending.',
                        {'z': K((0, 0.40, 'in'), (1, -0.12))}, dur=3.5, shutter=0.6,
                        phrase='fast pull back away from the subject', hailuo=['Pull out'], kling={'zoom': 9},
                        ltx='dolly_out'),
    'double_dolly': P('Double push', 'Dolly', 'Two pushes toward the subject with a beat of stillness between them.',
                      'Building tension in two steps; a reveal that lands on a second beat.',
                      {'z': K((0, 0, 'out3'), (0.35, 0.16, 'hold'), (0.55, 0.16, 'out3'), (0.9, 0.34, 'hold'), (1, 0.34))},
                      dur=4.5, shutter=0.55, phrase='two quick successive pushes in toward the subject with a pause between',
                      hailuo=['Push in'], ltx='dolly_in'),
    'push_through': P('Through the foreground', 'Dolly', 'The camera flies past the nearest layer (leaves, a frame, a railing) into the scene.',
                      'Openers that pass through something into the story; needs something in front of the subject.',
                      {'z': K((0, -0.05, 'in'), (1, 0.48))}, dur=4, shutter=0.6, near_fade=(0.02, 0.4),
                      phrase='the camera pushes through the foreground object into the scene', hailuo=['Push in'],
                      ltx='dolly_in'),
    'pull_through': P('Out through the foreground', 'Dolly', 'The camera backs out past a foreground layer that slides in front.',
                      'Endings that leave the scene through a frame, a window or foliage.',
                      {'z': K((0, 0.55, 'out'), (1, -0.05))}, dur=4, shutter=0.6, near_fade=(0.02, 0.4),
                      phrase='the camera pulls back out through the foreground object', hailuo=['Pull out'], ltx='dolly_out'),
    'truck_left': P('Truck left', 'Dolly', 'The whole camera slides left; strong parallax.',
                    'A walking-past feel, revealing what is beside the subject.',
                    {'x': K((0, 0.09, S), (1, -0.09))}, phrase='lateral truck left, the camera slides to the left',
                    hailuo=['Truck left'], kling={'horizontal': -5}, ltx='dolly_left', nova='truck left'),
    'truck_right': P('Truck right', 'Dolly', 'The whole camera slides right; strong parallax.',
                     'A walking-past feel, revealing what is beside the subject.',
                     {'x': K((0, -0.09, S), (1, 0.09))}, phrase='lateral truck right, the camera slides to the right',
                     hailuo=['Truck right'], kling={'horizontal': 5}, ltx='dolly_right', nova='truck right'),
    'slide_lock': P('Slide and hold', 'Dolly', 'Slides sideways while turning to keep the subject centred; the background swings behind it.',
                    'Product and portrait hero shots; a gentle arc without leaving the photo.',
                    {'x': K((0, -0.08, S), (1, 0.08))}, look=True, phrase='slow sideways slide keeping the subject centred, background parallax',
                    hailuo=['Truck right', 'Pan left'], kling={'horizontal': 4, 'tilt': -2}),
    # ------------------------------------------------------------------------------------------------ zoom
    'zoom_in': P('Zoom in', 'Zoom', 'Optical zoom: the frame magnifies, nothing shifts in depth.',
                 'Emphasis without parallax; flatter and more observational than a dolly.',
                 {'zoom': K((0, 1, S), (1, 1.35))}, phrase='slow optical zoom in', hailuo=['Zoom in'], kling={'zoom': -4},
                 nova='zoom in'),
    'zoom_out': P('Zoom out', 'Zoom', 'Optical zoom out: the frame widens with no change in perspective.',
                  'Quick context while keeping geometry stable.',
                  {'zoom': K((0, 1.35, S), (1, 1))}, phrase='slow optical zoom out', hailuo=['Zoom out'], kling={'zoom': 4},
                  nova='zoom out'),
    'crash_zoom_in': P('Crash zoom in', 'Zoom', 'A violent zoom onto the subject with motion blur, a small overshoot and a shake on landing.',
                       'Shock, comedy beats and sudden focus on a reaction.',
                       {'zoom': K((0, 1, 'expo_in'), (0.42, 2.35, 'out'), (0.55, 2.2, S), (1, 2.25)), 'aim': K((0, 0, 'expo_in'), (0.42, 1))},
                       dur=2.5, shutter=0.9, target='face', impact=0.42,
                       phrase='sudden crash zoom into the subject\'s face', hailuo=['Zoom in', 'Shake'], kling={'zoom': -10},
                       remade='Crash-zoom-in'),
    'crash_zoom_out': P('Crash zoom out', 'Zoom', 'A sudden zoom out from a tight frame to the wide scene.',
                        'Reveal how small the subject is, or punch out of a moment.',
                        {'zoom': K((0, 2.3, 'hold'), (0.25, 2.3, 'expo_out'), (0.65, 1.0, S), (1, 1.0)), 'aim': K((0, 1, 'hold'), (0.25, 1, 'expo_out'), (0.65, 0))},
                        dur=2.5, shutter=0.9, target='face', phrase='sudden crash zoom out from the face to the wide scene',
                        hailuo=['Zoom out', 'Shake'], kling={'zoom': 10}, remade='Crash-zoom-out'),
    'snap_zoom': P('Rapid zoom in', 'Zoom', 'A quick zoom from wide to medium that settles crisply.',
                   'Comedic or rhythmic emphasis; cutting to a beat.',
                   {'zoom': K((0, 1, 'hold'), (0.3, 1, 'out3'), (0.5, 1.7), (1, 1.7))}, dur=2.5, shutter=0.8, target='subject',
                   phrase='rapid snap zoom in on the subject', hailuo=['Zoom in']),
    'snap_zoom_out': P('Rapid zoom out', 'Zoom', 'A quick zoom from medium back to wide.',
                       'Comedic release; showing the reaction of the whole scene.',
                       {'zoom': K((0, 1.7, 'hold'), (0.3, 1.7, 'out3'), (0.5, 1), (1, 1))}, dur=2.5, shutter=0.8, target='subject',
                       phrase='rapid snap zoom out', hailuo=['Zoom out']),
    'yoyo_zoom': P('Yo-yo zoom', 'Zoom', 'Zooms in, back out and in again in rhythm.',
                   'Music beats, playful emphasis.',
                   {'zoom': K((0, 1, 'out3'), (0.25, 1.6, 'in'), (0.5, 1.05, 'out3'), (0.75, 1.7, 'in'), (1, 1.15))},
                   dur=3, shutter=0.7, target='subject', phrase='rhythmic zoom in and out like a yo-yo',
                   hailuo=['Zoom in', 'Zoom out', 'Zoom in'], hailuo_seq=True),
    'dolly_zoom_in': P('Dolly zoom in', 'Zoom', 'The camera pushes in while zooming out: the subject keeps its size and the background stretches away.',
                       'Unease and sudden realisation; the world seems to grow around the subject.',
                       {'z': K((0, 0, S), (1, 0.38))}, vertigo=True, dur=4,
                       phrase='dolly zoom: the camera pushes in while zooming out, the subject stays the same size while the background stretches',
                       hailuo=['Push in', 'Zoom out'], remade='Dolly-Effect'),
    'dolly_zoom_out': P('Dolly zoom out (vertigo)', 'Zoom', 'The camera pulls back while zooming in: the subject keeps its size and the background rushes toward it.',
                        'The classic vertigo effect: anxiety, dizziness, a world closing in.',
                        {'z': K((0, 0.38, S), (1, 0))}, vertigo=True, dur=4,
                        phrase='vertigo dolly zoom: the camera pulls back while zooming in, the background compresses toward the subject',
                        hailuo=['Pull out', 'Zoom in'], remade='Dolly-Effect'),
    'eyes_in': P('Into the eyes', 'Zoom', 'A fast push into the eyes, ending extremely close.',
                 'Dramatic realisation, horror, intensity; needs a visible face.',
                 {'zoom': K((0, 1, 'in3'), (0.8, 4.2, 'out'), (1, 4.4)), 'aim': K((0, 0, 'out'), (0.6, 1)), 'z': K((0, 0, 'in'), (1, 0.12))},
                 dur=3, shutter=0.8, target='eyes', phrase='fast push into an extreme close-up of the eyes',
                 hailuo=['Push in', 'Zoom in']),
    'mouth_in': P('Into the mouth', 'Zoom', 'A fast push to an extreme close-up of the mouth.',
                  'Comedy, eating and speaking moments; needs a visible face.',
                  {'zoom': K((0, 1, 'in3'), (0.8, 4.0, 'out'), (1, 4.2)), 'aim': K((0, 0, 'out'), (0.6, 1)), 'z': K((0, 0, 'in'), (1, 0.12))},
                  dur=3, shutter=0.8, target='mouth', phrase='fast push into an extreme close-up of the mouth', hailuo=['Push in']),
    'face_punch': P('Face punch-in', 'Zoom', 'A smooth push that ends on a close-up of the face.',
                    'Interviews and reactions; turns a wide portrait into a close-up.',
                    {'zoom': K((0, 1, S), (1, 2.1)), 'aim': K((0, 0, S), (1, 1)), 'z': K((0, 0, S), (1, 0.08))}, dur=4,
                    target='face', phrase='slow push in to a close-up of the face', hailuo=['Push in']),
    # ------------------------------------------------------------------------------------------------ pan / tilt / roll
    'pan_left': P('Pan left', 'Pan & tilt', 'The camera turns left on the spot.',
                  'Scanning a scene, following slow action, connecting two things in one frame.',
                  {'yaw': K((0, 4.5, S), (1, -4.5))}, phrase='slow pan left', hailuo=['Pan left'], kling={'tilt': -4},
                  nova='pan left'),
    'pan_right': P('Pan right', 'Pan & tilt', 'The camera turns right on the spot.',
                   'Scanning a scene, following slow action, connecting two things in one frame.',
                   {'yaw': K((0, -4.5, S), (1, 4.5))}, phrase='slow pan right', hailuo=['Pan right'], kling={'tilt': 4},
                   nova='pan right'),
    'tilt_up': P('Tilt up', 'Pan & tilt', 'The camera tips up on the spot.',
                 'Revealing height: buildings, trees, a full outfit, a hero.',
                 {'pitch': K((0, -3.5, S), (1, 3.5))}, phrase='slow tilt up', hailuo=['Tilt up'], kling={'pan': 4},
                 nova='tilt up'),
    'tilt_down': P('Tilt down', 'Pan & tilt', 'The camera tips down on the spot.',
                   'From sky or face down to a detail; endings that settle on the ground.',
                   {'pitch': K((0, 3.5, S), (1, -3.5))}, phrase='slow tilt down', hailuo=['Tilt down'], kling={'pan': -4},
                   nova='tilt down'),
    'whip_pan_left': P('Whip pan left', 'Pan & tilt', 'A pan so fast it smears into motion blur; used to cut away.',
                       'Energetic transitions; ends the shot on a blur you can cut from.',
                       {'yaw': K((0, 0, 'hold'), (0.35, 0, 'expo_in'), (1, -16))}, dur=1.6, shutter=1.0, whip=True,
                       phrase='very fast whip pan to the left with heavy motion blur', hailuo=['Pan left'], nova='whip pan left'),
    'whip_pan_right': P('Whip pan right', 'Pan & tilt', 'A pan so fast it smears into motion blur; used to cut away.',
                        'Energetic transitions; ends the shot on a blur you can cut from.',
                        {'yaw': K((0, 0, 'hold'), (0.35, 0, 'expo_in'), (1, 16))}, dur=1.6, shutter=1.0, whip=True,
                        phrase='very fast whip pan to the right with heavy motion blur', hailuo=['Pan right'], nova='whip pan right'),
    'dutch_in': P('Dutch angle', 'Pan & tilt', 'The horizon slowly rolls off level while pushing in slightly.',
                  'Unease, madness, a world off balance.',
                  {'roll': K((0, 0, S), (1, 11)), 'z': K((0, 0, S), (1, 0.08))}, dur=4,
                  phrase='the camera slowly rolls into a tilted dutch angle', kling={'roll': 5}, nova='camera rolls clockwise'),
    'roll_spin': P('Barrel roll', 'Pan & tilt', 'A full 360 degree roll while pushing in.',
                   'Transitions and dream or dizzy moments.',
                   {'roll': K((0, 0, 'smoother'), (1, 360)), 'zoom': K((0, 1.35, S), (1, 1.6)), 'z': K((0, 0, S), (1, 0.1))},
                   dur=3, shutter=0.7, phrase='the camera does a full barrel roll while pushing in', kling={'roll': 10},
                   nova='camera rolls clockwise'),
    # ------------------------------------------------------------------------------------------------ crane / jib
    'crane_up': P('Crane up', 'Crane', 'The camera rises while tipping down to keep the subject in frame.',
                  'Reveals and endings: rising above the subject to show the world around it.',
                  {'y': K((0, 0.06, S), (1, -0.16)), 'z': K((0, 0, S), (1, -0.05))}, look=True,
                  phrase='crane shot rising up and over the subject', hailuo=['Pedestal up', 'Tilt down'],
                  kling={'vertical': 5}, ltx='jib_up', remade='Crane_up'),
    'crane_down': P('Crane down', 'Crane', 'The camera descends from above while tipping up to the subject.',
                    'Openings that come down into the scene and arrive at the subject.',
                    {'y': K((0, -0.16, S), (1, 0.06)), 'z': K((0, -0.05, S), (1, 0))}, look=True,
                    phrase='crane shot descending toward the subject', hailuo=['Pedestal down', 'Tilt up'],
                    kling={'vertical': -5}, ltx='jib_down', remade='Crane-down'),
    'pedestal_up': P('Jib up', 'Crane', 'The whole camera rises straight up without turning.',
                     'Clean vertical reveals; product shots.',
                     {'y': K((0, 0.07, S), (1, -0.07))}, phrase='the camera rises straight up, jib up',
                     hailuo=['Pedestal up'], kling={'vertical': 4}, ltx='jib_up', nova='pedestal up'),
    'pedestal_down': P('Jib down', 'Crane', 'The whole camera lowers straight down without turning.',
                       'Clean vertical moves that settle onto a subject.',
                       {'y': K((0, -0.07, S), (1, 0.07))}, phrase='the camera lowers straight down, jib down',
                       hailuo=['Pedestal down'], kling={'vertical': -4}, ltx='jib_down', nova='pedestal down'),
    'crane_over': P('Crane over the top', 'Crane', 'Rises high and tips down steeply over the subject.',
                    'Overviews and endings; the subject becomes small in its world.',
                    {'y': K((0, 0, S), (1, -0.24)), 'z': K((0, 0, S), (1, 0.06)), 'pitch': K((0, 0, S), (1, -6))}, look=True, dur=5,
                    phrase='the camera cranes up and over the subject looking down', hailuo=['Pedestal up', 'Tilt down'],
                    remade='Crane_over_the_head'),
    'hero_rise': P('Hero shot', 'Crane', 'From low, the camera pushes in and tips up so the subject looms.',
                   'Power, triumph, a hero moment.',
                   {'y': K((0, 0.1, S), (1, 0.04)), 'z': K((0, 0, S), (1, 0.18)), 'pitch': K((0, -2, S), (1, 2.5))}, look=True,
                   phrase='low angle hero shot, the camera pushes in from below and tilts up as the subject looms',
                   hailuo=['Pedestal down', 'Tilt up']),
    'aerial_pullback': P('Aerial pull back', 'Crane', 'Pulls back and rises like a drone, tipping down over the scene.',
                         'Epic endings; showing the scale of a place.',
                         {'z': K((0, 0.12, S), (1, -0.18)), 'y': K((0, 0.02, S), (1, -0.16)), 'pitch': K((0, 0, S), (1, -3))},
                         look=True, dur=6, phrase='aerial drone shot pulling back and rising to reveal the landscape',
                         hailuo=['Pull out', 'Pedestal up'], nova='aerial shot'),
    'incline': P('Incline', 'Crane', 'A diagonal rise across the scene.',
                 'Landscape openers; climbing energy.',
                 {'y': K((0, 0.07, S), (1, -0.08)), 'x': K((0, -0.07, S), (1, 0.07))},
                 phrase='the camera rises diagonally across the scene', hailuo=['Truck right', 'Pedestal up']),
    # ------------------------------------------------------------------------------------------------ orbit
    'arc_left': P('Arc left', 'Orbit', 'Circles left around the subject, keeping it centred.',
                  'Hero and product shots; shows the subject has three dimensions.',
                  {'x': K((0, 0.1, S), (1, -0.1)), 'z': K((0, -0.015, S), (0.5, 0.015, S), (1, -0.015))}, look=True,
                  phrase='the camera arcs left around the subject', hailuo=['Truck left', 'Pan right', 'Tracking shot'], kling={'horizontal': -4},
                  nova='arc shot', remade='Arc_shot'),
    'arc_right': P('Arc right', 'Orbit', 'Circles right around the subject, keeping it centred.',
                   'Hero and product shots; shows the subject has three dimensions.',
                   {'x': K((0, -0.1, S), (1, 0.1)), 'z': K((0, -0.015, S), (0.5, 0.015, S), (1, -0.015))}, look=True,
                   phrase='the camera arcs right around the subject', hailuo=['Truck right', 'Pan left', 'Tracking shot'], kling={'horizontal': 4},
                   nova='arc shot', remade='Arc_shot'),
    'orbit_swing': P('Orbit swing', 'Orbit', 'Swings around the subject one way, then back, like a pendulum.',
                     'The most a single photo allows of a 360 orbit; product spins and portraits.',
                     {'x': K((0, 0, 'out'), (0.3, 0.11, 'smooth'), (0.75, -0.11, 'smooth'), (1, -0.03))}, look=True, dur=6,
                     phrase='the camera orbits around the subject', hailuo=['Truck left', 'Pan right', 'Tracking shot'], kling={'horizontal': -5},
                     remade='360-Orbit'),
    'bullet_time': P('Frozen moment', 'Orbit', 'Time freezes while the camera swings around the subject, fast-slow-fast.',
                     'The peak of an action; a jump, a splash, a dramatic pose.',
                     {'x': K((0, 0.13, 'linear'), (1, -0.13)), 'zoom': K((0, 1.05, S), (0.5, 1.12, S), (1, 1.05))}, look=True,
                     time='bullet', dur=4, shutter=0.6, fx=['flash_in'],
                     phrase='bullet time: the moment is frozen while the camera sweeps around the subject',
                     hailuo=['Truck left', 'Pan right', 'Tracking shot'], remade='matrix-shot'),
    'turntable': P('Turntable', 'Orbit', 'A slow, even half-arc with a gentle push, like a product on a turntable.',
                   'Products, sculptures, food.',
                   {'x': K((0, -0.09, 'linear'), (1, 0.09)), 'z': K((0, 0, S), (1, 0.06))}, look=True, dur=6,
                   phrase='slow turntable orbit around the product', hailuo=['Truck right', 'Pan left', 'Tracking shot'], kling={'horizontal': 3}),
    # ------------------------------------------------------------------------------------------------ handheld
    'handheld': P('Handheld', 'Handheld', 'A person holding the camera: small natural drift and breathing.',
                  'Realism, documentary, behind-the-scenes; makes a still feel observed.',
                  {'z': K((0, 0, 'cruise'), (1, 0.04))}, shake=0.55, dur=5,
                  phrase='handheld camera with subtle natural shake', hailuo=['Shake']),
    'steadicam_push': P('Steadicam approach', 'Handheld', 'Walks toward the subject with the gentle bob of a stabiliser.',
                        'The most embodied approach: research found a Steadicam approach drew the strongest motor response in viewers.',
                        {'z': K((0, 0, 'cruise'), (1, 0.25))}, shake=0.25, bob=True, dur=5,
                        phrase='smooth steadicam shot walking toward the subject', hailuo=['Push in', 'Tracking shot']),
    'shaky': P('Run and gun', 'Handheld', 'Energetic handheld with bigger jolts.',
               'Action, chaos, found footage, behind the scenes.',
               {'z': K((0, 0, 'cruise'), (1, 0.06))}, shake=1.6, dur=4, shutter=0.6,
               phrase='shaky handheld camera, energetic and chaotic', hailuo=['Shake']),
    'impact': P('Impact shake', 'Handheld', 'Still, then a sharp jolt that rings out.',
                'Explosions, landings, a door slam, a bass drop.',
                {'zoom': K((0, 1.02, 'hold'), (0.3, 1.02, 'out'), (0.36, 1.1, S), (1, 1.04))}, impact=0.3, dur=3,
                phrase='the camera is jolted by an impact and shakes', hailuo=['Shake']),
    'body_cam': P('Body rig', 'Handheld', 'The subject stays locked in frame while the world sways around it, as with a body-mounted rig.',
                  'Disorientation, drunkenness, running, panic.',
                  {}, rig=True, shake=1.2, dur=4, phrase='snorricam body-mounted camera, the subject stays fixed while the world sways',
                  hailuo=['Tracking shot', 'Shake']),
    'follow': P('Head tracking', 'Handheld', 'The camera follows the subject: the subject stays put while the background drifts past.',
                'Walking and travelling shots; following a person.',
                {}, rig=True, rig_drift=0.11, shake=0.3, dur=5,
                phrase='tracking shot following the subject, the background moves past', hailuo=['Tracking shot']),
    # ------------------------------------------------------------------------------------------------ drone & speed
    'fpv_dive': P('FPV dive', 'Drone', 'A racing-drone rush forward with banking roll and vibration.',
                  'Adrenaline openers, sport, landscapes.',
                  {'z': K((0, -0.05, 'in'), (1, 0.42)), 'roll': K((0, -8, S), (0.5, 6, S), (1, -3)), 'y': K((0, -0.04, S), (1, 0.03))},
                  shake=0.5, dur=3.5, shutter=0.7, phrase='FPV drone shot diving fast toward the subject with banking turns',
                  hailuo=['Push in', 'Shake'], nova='FPV drone shot'),
    'fpv_flyby': P('FPV fly-by', 'Drone', 'Banks and sweeps sideways past the subject.',
                   'Energetic transitions across a landscape.',
                   {'x': K((0, -0.18, S), (1, 0.18)), 'z': K((0, -0.03, S), (1, 0.2)), 'roll': K((0, 9, S), (1, -9))},
                   shake=0.35, dur=3.5, shutter=0.7, phrase='FPV drone flying past the subject with a banking roll',
                   hailuo=['Truck right', 'Push in']),
    'drone_rise': P('Drone rise', 'Drone', 'Lifts straight up and tips down over the scene, slowly.',
                    'Calm establishing shots and endings.',
                    {'y': K((0, 0.05, S), (1, -0.18)), 'pitch': K((0, 1, S), (1, -4))}, dur=6,
                    phrase='drone slowly rising and tilting down over the scene', hailuo=['Pedestal up', 'Tilt down'],
                    nova='aerial shot'),
    'hyperlapse': P('Hyperlapse', 'Drone', 'Moves forward in quick steps with tiny pauses, like a time-lapse on the move.',
                    'Cities, journeys, the passing of time.',
                    {'z': K((0, -0.02, 'linear'), (1, 0.4))}, time='steps', shake=0.2, dur=4, shutter=0.3,
                    phrase='hyperlapse moving forward through the scene', nova='hyperlapse'),
    'road_rush': P('Road rush', 'Drone', 'Speed: a fast forward rush with vibration and speed streaks.',
                   'Car commercials, racing, urgency.',
                   {'z': K((0, 0, 'linear'), (1, 0.5))}, shake=0.6, dur=3, shutter=0.9, fx=['speed_lines'],
                   phrase='fast low camera rushing forward along the road with motion blur', hailuo=['Push in', 'Shake'],
                   remade='Car-chase'),
    # ------------------------------------------------------------------------------------------------ focus & lens
    'rack_focus_back': P('Focus to background', 'Focus & lens', 'Focus moves from the subject to the background.',
                         'Shift attention to what lies behind; reveal a second subject.',
                         {'focus': K((0, 1, 'hold'), (0.25, 1, 'smoother'), (0.75, 6), (1, 6)), 'z': K((0, 0, 'cruise'), (1, 0.03))},
                         aperture=0.75, dur=4, phrase='rack focus from the subject to the background',
                         ltx='focus_shift'),
    'rack_focus_front': P('Focus to subject', 'Focus & lens', 'Focus moves from the background to the subject.',
                          'Land attention on the subject after setting the scene.',
                          {'focus': K((0, 6, 'hold'), (0.25, 6, 'smoother'), (0.75, 1), (1, 1)), 'z': K((0, 0, 'cruise'), (1, 0.03))},
                          aperture=0.75, dur=4, phrase='rack focus from the background to the subject', ltx='focus_shift'),
    'focus_reveal': P('Focus pull reveal', 'Focus & lens', 'Opens fully blurred, then the subject snaps into focus.',
                      'Openers and dream-like reveals.',
                      {'focus': K((0, 0.3, 'out3'), (0.6, 1), (1, 1)), 'z': K((0, 0, 'cruise'), (1, 0.05))}, aperture=1.0, dur=4,
                      phrase='opens out of focus then the subject comes into sharp focus'),
    'shallow_push': P('Portrait push', 'Focus & lens', 'A slow push with a shallow depth of field.',
                      'Portraits and products: separates the subject from a busy background.',
                      {'z': K((0, 0, S), (1, 0.16))}, focus_on=True, aperture=0.6, dur=5,
                      phrase='slow push in on the subject, shallow depth of field, creamy background bokeh', hailuo=['Push in']),
    'fisheye_push': P('Fisheye push', 'Focus & lens', 'A push through an ultra-wide fisheye lens.',
                      'Skate, street, music video energy; comedy close-ups.',
                      {'z': K((0, 0, S), (1, 0.3))}, lens='fisheye', dur=4, phrase='fisheye lens push in, strong barrel distortion',
                      hailuo=['Push in']),
    'miniature': P('Miniature', 'Focus & lens', 'Tilt-shift look: a narrow band in focus and saturated colour, so the scene looks like a model.',
                   'Cities and landscapes seen from above; playful time-lapse feel.',
                   {'x': K((0, -0.04, 'cruise'), (1, 0.04))}, tiltshift=True, dur=5,
                   phrase='tilt-shift miniature effect, narrow band of focus, toy-like scene'),
    'long_exposure': P('Low shutter', 'Focus & lens', 'A slow drift recorded with a very long shutter, so motion smears into trails.',
                       'Dreamy, drunk or time-passing moments; night lights.',
                       {'x': K((0, -0.05, S), (1, 0.05)), 'yaw': K((0, -1.2, S), (1, 1.2))}, shutter=4.0, dur=4,
                       phrase='long exposure low shutter speed, motion trails and smeared light'),
    # ------------------------------------------------------------------------------------------------ creative
    'wiggle': P('Wigglegram', 'Creative', 'Flicks between two nearby viewpoints a few times a second: a 3D wiggle.',
                'Retro 3D-photo feel; social loops.',
                {}, wiggle=True, dur=3, phrase='stereoscopic wigglegram, the viewpoint flicks left and right'),
    'vertigo_spiral': P('Vertigo spiral', 'Creative', 'A dolly zoom with a slow roll: the world bends around the subject.',
                        'Dreams, drugs, panic.',
                        {'z': K((0, 0.3, S), (1, 0)), 'roll': K((0, -8, S), (1, 8))}, vertigo=True, dur=4,
                        phrase='dolly zoom combined with a slow camera roll, the background warps around the subject'),
    'float': P('Levitate', 'Creative', 'The subject floats up from its place, casting a shadow, while the camera holds.',
               'Magic, dreams, product hero moments.',
               {'z': K((0, 0, 'cruise'), (1, 0.03))}, levitate=0.06, dur=4,
               phrase='the subject slowly levitates and floats in the air'),
    'reveal_flash': P('Flash reveal', 'Creative', 'A white flash that settles into a slow push.',
                      'Fashion, paparazzi, a beat drop opener.',
                      {'z': K((0, 0.04, 'out3'), (1, 0.14))}, fx=['flash_in'], dur=3,
                      phrase='camera flash pops, then a slow push in'),
}

GROUPS = ['Still', 'Dolly', 'Zoom', 'Pan & tilt', 'Crane', 'Orbit', 'Handheld', 'Drone', 'Focus & lens', 'Creative']

ALIASES = {
    'push in': 'dolly_in', 'pull out': 'dolly_out', 'push-in': 'dolly_in', 'ken burns': 'breathe', 'orbit': 'orbit_swing',
    '360 orbit': 'orbit_swing', 'vertigo': 'dolly_zoom_out', 'dolly zoom': 'dolly_zoom_out', 'bullet time': 'bullet_time',
    'crash zoom': 'crash_zoom_in', 'whip pan': 'whip_pan_right', 'snorricam': 'body_cam', 'jib up': 'pedestal_up',
    'jib down': 'pedestal_down', 'super dolly in': 'dolly_in_fast', 'super dolly out': 'dolly_out_fast',
    'through object in': 'push_through', 'through object out': 'pull_through', 'lazy susan': 'turntable',
    'focus change': 'rack_focus_back', 'low shutter': 'long_exposure', 'robo arm': 'snap_zoom', 'hero cam': 'hero_rise',
    'dutch angle': 'dutch_in', 'fpv drone': 'fpv_dive', 'head tracking': 'follow', 'static': 'static',
    'eyes in': 'eyes_in', 'mouth in': 'mouth_in', 'double dolly': 'double_dolly', 'yoyo zoom': 'yoyo_zoom',
    'rapid zoom in': 'snap_zoom', 'rapid zoom out': 'snap_zoom_out', 'arc left': 'arc_left', 'arc right': 'arc_right',
    'crane over the head': 'crane_over', 'aerial pullback': 'aerial_pullback', 'fisheye': 'fisheye_push',
    'general': 'drift', 'dolly left': 'truck_left', 'dolly right': 'truck_right', 'car chasing': 'road_rush',
    'car grip': 'follow', 'overhead': 'crane_over', '3d rotation': 'turntable', 'flying cam transition': 'fpv_flyby',
    'eating zoom': 'mouth_in',
}


def find(name):
    k = (name or '').strip().lower()
    if k in PRESETS:
        return k
    k2 = k.replace('-', '_').replace(' ', '_')
    if k2 in PRESETS:
        return k2
    k3 = k.replace('_', ' ').replace('-', ' ')
    if k3 in ALIASES:
        return ALIASES[k3]
    for pid, p in PRESETS.items():
        if p['label'].lower() == k3:
            return pid
    raise KeyError(f'unknown preset {name!r}; run "presets" to list them')


def sample(track, t):
    """Value of a keyframed track at t (0..1)."""
    if not track:
        return None
    if t <= track[0][0]:
        return track[0][1]
    for i in range(len(track) - 1):
        a, b = track[i], track[i + 1]
        if a[0] <= t <= b[0]:
            ease = EASES[a[2] if len(a) > 2 else 'smooth']
            u = (t - a[0]) / max(1e-9, b[0] - a[0])
            return a[1] + (b[1] - a[1]) * ease(u)
    return track[-1][1]
