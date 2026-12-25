# Camera moves

Generated from `scripts/cs_presets.py` by `cinestudio.py docs`. Length is the default in seconds; `--dur` changes it and `--intensity` scales the move. The last columns give the same move for other tools: MiniMax Hailuo bracket commands, Kling `camera_control`, LTX preset, Wan LoRA, and the nearest motion preset by name in Higgsfield.

## Still

| Move | What it does | Use it for | s | Hailuo | Kling | LTX | Wan LoRA | Higgsfield |
|---|---|---|---|---|---|---|---|---|
| `static` Static | Locked-off camera; only the effects move. | Let a look, particles or light carry the shot; product and portrait holds. | 4 | Static shot |  | static |  | Static |
| `breathe` Breathing hold | An almost still frame with a slow 4 percent push and a hint of drift. | Calm openers, quotes and titles over a photo; feels alive without calling attention to the camera. | 6 | Push in |  | dolly_in |  |  |
| `drift` Parallax drift | Slow sideways glide that shows depth: near things slide past far ones. | The safest way to make any photo feel three-dimensional; B-roll, travel, memories. | 6 | Truck right | horizontal 3 | dolly_right |  |  |

## Dolly

| Move | What it does | Use it for | s | Hailuo | Kling | LTX | Wan LoRA | Higgsfield |
|---|---|---|---|---|---|---|---|---|
| `dolly_in` Dolly in | The camera travels toward the subject; the subject grows faster than the background. | Openers and moments of realisation; draws the viewer into the subject. A physical move, not a zoom. | 5 | Push in | zoom -5 | dolly_in |  | Dolly In |
| `dolly_out` Dolly out | The camera backs away, revealing more of the place around the subject. | Endings and reveals; shows where the subject is, isolation or scale. | 5 | Pull out | zoom 5 | dolly_out |  | Dolly Out |
| `dolly_in_fast` Super dolly in | A long, fast push that rushes at the subject and eases to a stop. | Energy and urgency; music-video and trailer beats. | 3.5 | Push in | zoom -9 | dolly_in |  | Super Dolly In |
| `dolly_out_fast` Super dolly out | A fast pull back that snaps away from the subject. | Sudden isolation or a punchy ending. | 3.5 | Pull out | zoom 9 | dolly_out |  | Super Dolly Out |
| `double_dolly` Double push | Two pushes toward the subject with a beat of stillness between them. | Building tension in two steps; a reveal that lands on a second beat. | 4.5 | Push in |  | dolly_in |  | Double Dolly |
| `push_through` Through the foreground | The camera flies past the nearest layer (leaves, a frame, a railing) into the scene. | Openers that pass through something into the story; needs something in front of the subject. | 4 | Push in |  | dolly_in |  | Through Object In |
| `pull_through` Out through the foreground | The camera backs out past a foreground layer that slides in front. | Endings that leave the scene through a frame, a window or foliage. | 4 | Pull out |  | dolly_out |  | Through Object Out |
| `truck_left` Truck left | The whole camera slides left; strong parallax. | A walking-past feel, revealing what is beside the subject. | 5 | Truck left | horizontal -5 | dolly_left |  | Dolly Left |
| `truck_right` Truck right | The whole camera slides right; strong parallax. | A walking-past feel, revealing what is beside the subject. | 5 | Truck right | horizontal 5 | dolly_right |  | Dolly Right |
| `slide_lock` Slide and hold | Slides sideways while turning to keep the subject centred; the background swings behind it. | Product and portrait hero shots; a gentle arc without leaving the photo. | 5 | Truck right, Pan left | horizontal 4, tilt -2 |  |  |  |

## Zoom

| Move | What it does | Use it for | s | Hailuo | Kling | LTX | Wan LoRA | Higgsfield |
|---|---|---|---|---|---|---|---|---|
| `zoom_in` Zoom in | Optical zoom: the frame magnifies, nothing shifts in depth. | Emphasis without parallax; flatter and more observational than a dolly. | 5 | Zoom in | zoom -4 |  |  | Zoom In |
| `zoom_out` Zoom out | Optical zoom out: the frame widens with no change in perspective. | Quick context while keeping geometry stable. | 5 | Zoom out | zoom 4 |  |  | Zoom Out |
| `crash_zoom_in` Crash zoom in | A violent zoom onto the subject with motion blur, a small overshoot and a shake on landing. | Shock, comedy beats and sudden focus on a reaction. | 2.5 | Zoom in, Shake | zoom -10 |  | Crash-zoom-in | Crash Zoom In |
| `crash_zoom_out` Crash zoom out | A sudden zoom out from a tight frame to the wide scene. | Reveal how small the subject is, or punch out of a moment. | 2.5 | Zoom out, Shake | zoom 10 |  | Crash-zoom-out | Crash Zoom Out |
| `snap_zoom` Rapid zoom in | A quick zoom from wide to medium that settles crisply. | Comedic or rhythmic emphasis; cutting to a beat. | 2.5 | Zoom in |  |  |  | Rapid Zoom In |
| `snap_zoom_out` Rapid zoom out | A quick zoom from medium back to wide. | Comedic release; showing the reaction of the whole scene. | 2.5 | Zoom out |  |  |  | Rapid Zoom Out |
| `yoyo_zoom` Yo-yo zoom | Zooms in, back out and in again in rhythm. | Music beats, playful emphasis. | 3 | Zoom in, Zoom out, Zoom in |  |  |  | YoYo Zoom |
| `dolly_zoom_in` Dolly zoom in | The camera pushes in while zooming out: the subject keeps its size and the background stretches away. | Unease and sudden realisation; the world seems to grow around the subject. | 4 | Push in, Zoom out |  |  | Dolly-Effect | Dolly Zoom In |
| `dolly_zoom_out` Dolly zoom out (vertigo) | The camera pulls back while zooming in: the subject keeps its size and the background rushes toward it. | The classic vertigo effect: anxiety, dizziness, a world closing in. | 4 | Pull out, Zoom in |  |  | Dolly-Effect | Dolly Zoom Out |
| `eyes_in` Into the eyes | A fast push into the eyes, ending extremely close. | Dramatic realisation, horror, intensity; needs a visible face. | 3 | Push in, Zoom in |  |  | Eye-Close-Up | Eyes In |
| `mouth_in` Into the mouth | A fast push to an extreme close-up of the mouth. | Comedy, eating and speaking moments; needs a visible face. | 3 | Push in |  |  |  | Mouth In |
| `face_punch` Face punch-in | A smooth push that ends on a close-up of the face. | Interviews and reactions; turns a wide portrait into a close-up. | 4 | Push in |  |  |  |  |

## Pan & tilt

| Move | What it does | Use it for | s | Hailuo | Kling | LTX | Wan LoRA | Higgsfield |
|---|---|---|---|---|---|---|---|---|
| `pan_left` Pan left | The camera turns left on the spot. | Scanning a scene, following slow action, connecting two things in one frame. | 5 | Pan left | tilt -4 |  |  | Pan Left |
| `pan_right` Pan right | The camera turns right on the spot. | Scanning a scene, following slow action, connecting two things in one frame. | 5 | Pan right | tilt 4 |  |  | Pan Right |
| `tilt_up` Tilt up | The camera tips up on the spot. | Revealing height: buildings, trees, a full outfit, a hero. | 5 | Tilt up | pan 4 |  |  | Tilt up |
| `tilt_down` Tilt down | The camera tips down on the spot. | From sky or face down to a detail; endings that settle on the ground. | 5 | Tilt down | pan -4 |  |  | Tilt Down |
| `whip_pan_left` Whip pan left | A pan so fast it smears into motion blur; used to cut away. | Energetic transitions; ends the shot on a blur you can cut from. | 1.6 | Pan left |  |  |  | Whip Pan |
| `whip_pan_right` Whip pan right | A pan so fast it smears into motion blur; used to cut away. | Energetic transitions; ends the shot on a blur you can cut from. | 1.6 | Pan right |  |  |  | Whip Pan |
| `dutch_in` Dutch angle | The horizon slowly rolls off level while pushing in slightly. | Unease, madness, a world off balance. | 4 |  | roll 5 |  |  | Dutch Angle |
| `roll_spin` Barrel roll | A full 360 degree roll while pushing in. | Transitions and dream or dizzy moments. | 3 |  | roll 10 |  |  |  |

## Crane

| Move | What it does | Use it for | s | Hailuo | Kling | LTX | Wan LoRA | Higgsfield |
|---|---|---|---|---|---|---|---|---|
| `crane_up` Crane up | The camera rises while tipping down to keep the subject in frame. | Reveals and endings: rising above the subject to show the world around it. | 5 | Pedestal up, Tilt down | vertical 5 | jib_up | Crane_up | Crane Up |
| `crane_down` Crane down | The camera descends from above while tipping up to the subject. | Openings that come down into the scene and arrive at the subject. | 5 | Pedestal down, Tilt up | vertical -5 | jib_down | Crane-down | Crane Down |
| `pedestal_up` Jib up | The whole camera rises straight up without turning. | Clean vertical reveals; product shots. | 5 | Pedestal up | vertical 4 | jib_up |  | Jib up |
| `pedestal_down` Jib down | The whole camera lowers straight down without turning. | Clean vertical moves that settle onto a subject. | 5 | Pedestal down | vertical -4 | jib_down |  | Jib down |
| `crane_over` Crane over the top | Rises high and tips down steeply over the subject. | Overviews and endings; the subject becomes small in its world. | 5 | Pedestal up, Tilt down |  |  | Crane_over_the_head | Crane Over The Head |
| `hero_rise` Hero shot | From low, the camera pushes in and tips up so the subject looms. | Power, triumph, a hero moment. | 5 | Pedestal down, Tilt up | forward_up |  |  | Hero Cam |
| `aerial_pullback` Aerial pull back | Pulls back and rises like a drone, tipping down over the scene. | Epic endings; showing the scale of a place. | 6 | Pull out, Pedestal up |  |  |  | Aerial Pullback |
| `incline` Incline | A diagonal rise across the scene. | Landscape openers; climbing energy. | 5 | Truck right, Pedestal up |  |  |  | Incline |

## Orbit

| Move | What it does | Use it for | s | Hailuo | Kling | LTX | Wan LoRA | Higgsfield |
|---|---|---|---|---|---|---|---|---|
| `arc_left` Arc left | Circles left around the subject, keeping it centred. | Hero and product shots; shows the subject has three dimensions. | 5 | Truck left, Pan right, Tracking shot | horizontal -4 |  | Arc_shot | Arc Left |
| `arc_right` Arc right | Circles right around the subject, keeping it centred. | Hero and product shots; shows the subject has three dimensions. | 5 | Truck right, Pan left, Tracking shot | horizontal 4 |  | Arc_shot | Arc Right |
| `orbit_swing` Orbit swing | Swings around the subject one way, then back, like a pendulum. | The most a single photo allows of a 360 orbit; product spins and portraits. | 6 | Truck left, Pan right, Tracking shot | horizontal -5 |  | 360-Orbit | 360 Orbit |
| `bullet_time` Frozen moment | Time freezes while the camera swings around the subject, fast-slow-fast. | The peak of an action; a jump, a splash, a dramatic pose. | 4 | Truck left, Pan right, Tracking shot |  |  | matrix-shot | Bullet Time |
| `turntable` Turntable | A slow, even half-arc with a gentle push, like a product on a turntable. | Products, sculptures, food. | 6 | Truck right, Pan left, Tracking shot | horizontal 3 |  |  | Lazy Susan |

## Handheld

| Move | What it does | Use it for | s | Hailuo | Kling | LTX | Wan LoRA | Higgsfield |
|---|---|---|---|---|---|---|---|---|
| `handheld` Handheld | A person holding the camera: small natural drift and breathing. | Realism, documentary, behind-the-scenes; makes a still feel observed. | 5 | Shake |  |  |  | Handheld |
| `steadicam_push` Steadicam approach | Walks toward the subject with the gentle bob of a stabiliser. | The most embodied approach: research found a Steadicam approach drew the strongest motor response in viewers. | 5 | Push in, Tracking shot |  |  |  |  |
| `shaky` Run and gun | Energetic handheld with bigger jolts. | Action, chaos, found footage, behind the scenes. | 4 | Shake |  |  |  |  |
| `impact` Impact shake | Still, then a sharp jolt that rings out. | Explosions, landings, a door slam, a bass drop. | 3 | Shake |  |  |  |  |
| `body_cam` Body rig | The subject stays locked in frame while the world sways around it, as with a body-mounted rig. | Disorientation, drunkenness, running, panic. | 4 | Tracking shot, Shake |  |  |  | Snorricam |
| `follow` Head tracking | The camera follows the subject: the subject stays put while the background drifts past. | Walking and travelling shots; following a person. | 5 | Tracking shot |  |  |  | Head Tracking |

## Drone

| Move | What it does | Use it for | s | Hailuo | Kling | LTX | Wan LoRA | Higgsfield |
|---|---|---|---|---|---|---|---|---|
| `fpv_dive` FPV dive | A racing-drone rush forward with banking roll and vibration. | Adrenaline openers, sport, landscapes. | 3.5 | Push in, Shake |  |  |  | FPV Drone |
| `fpv_flyby` FPV fly-by | Banks and sweeps sideways past the subject. | Energetic transitions across a landscape. | 3.5 | Truck right, Push in |  |  |  | FPV Drone |
| `drone_rise` Drone rise | Lifts straight up and tips down over the scene, slowly. | Calm establishing shots and endings. | 6 | Pedestal up, Tilt down |  |  |  |  |
| `hyperlapse` Hyperlapse | Moves forward in quick steps with tiny pauses, like a time-lapse on the move. | Cities, journeys, the passing of time. | 4 |  |  |  |  | Hyperlapse |
| `road_rush` Road rush | Speed: a fast forward rush with vibration and speed streaks. | Car commercials, racing, urgency. | 3 | Push in, Shake |  |  | Car-chase | Road Rush |

## Focus & lens

| Move | What it does | Use it for | s | Hailuo | Kling | LTX | Wan LoRA | Higgsfield |
|---|---|---|---|---|---|---|---|---|
| `rack_focus_back` Focus to background | Focus moves from the subject to the background. | Shift attention to what lies behind; reveal a second subject. | 4 |  |  | focus_shift |  | Focus Change |
| `rack_focus_front` Focus to subject | Focus moves from the background to the subject. | Land attention on the subject after setting the scene. | 4 |  |  | focus_shift |  | Focus Change |
| `focus_reveal` Focus pull reveal | Opens fully blurred, then the subject snaps into focus. | Openers and dream-like reveals. | 4 |  |  |  |  |  |
| `shallow_push` Portrait push | A slow push with a shallow depth of field. | Portraits and products: separates the subject from a busy background. | 5 | Push in |  |  |  |  |
| `fisheye_push` Fisheye push | A push through an ultra-wide fisheye lens. | Skate, street, music video energy; comedy close-ups. | 4 | Push in |  |  | Tiny-Planet-Fisheye | Fisheye |
| `miniature` Miniature | Tilt-shift look: a narrow band in focus and saturated colour, so the scene looks like a model. | Cities and landscapes seen from above; playful time-lapse feel. | 5 |  |  |  |  |  |
| `long_exposure` Low shutter | A slow drift recorded with a very long shutter, so motion smears into trails. | Dreamy, drunk or time-passing moments; night lights. | 4 |  |  |  |  | Low Shutter |

## Creative

| Move | What it does | Use it for | s | Hailuo | Kling | LTX | Wan LoRA | Higgsfield |
|---|---|---|---|---|---|---|---|---|
| `wiggle` Wigglegram | Flicks between two nearby viewpoints a few times a second: a 3D wiggle. | Retro 3D-photo feel; social loops. | 3 |  |  |  |  | Wiggle |
| `vertigo_spiral` Vertigo spiral | A dolly zoom with a slow roll: the world bends around the subject. | Dreams, drugs, panic. | 4 |  |  |  |  |  |
| `float` Levitate | The subject floats up from its place, casting a shadow, while the camera holds. | Magic, dreams, product hero moments. | 4 |  |  |  |  |  |
| `reveal_flash` Flash reveal | A white flash that settles into a slow push. | Fashion, paparazzi, a beat drop opener. | 3 |  |  |  |  |  |

Aliases accepted by `--preset`: "360 orbit", "3d rotation", "aerial pullback", "arc left", "arc right", "bullet time", "car chasing", "car grip", "crane over the head", "crash zoom", "dolly left", "dolly right", "dolly zoom", "double dolly", "dutch angle", "eating zoom", "eyes in", "fisheye", "flying cam transition", "focus change", "fpv drone", "general", "head tracking", "hero cam", "jib down", "jib up", "ken burns", "lazy susan", "low shutter", "mouth in", "orbit", "overhead", "pull out", "push in", "push-in", "rapid zoom in", "rapid zoom out", "robo arm", "snorricam", "static", "super dolly in", "super dolly out", "through object in", "through object out", "vertigo", "whip pan", "yoyo zoom".
