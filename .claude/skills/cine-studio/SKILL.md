---
name: cine-studio
description: Turns one photo into a cinematic camera shot on this machine, free and without a GPU - 68 named moves (dolly, crash zoom, dolly zoom, crane, orbit, bullet time, FPV, rack focus, handheld and more), 26 colour looks and 34 effects, rendered as real parallax from depth and cut-out layers - and joins shots into reels. It also writes the same move as camera wording for AI video models (MiniMax Hailuo, Kling, LTX, Wan LoRAs, Veo, Seedance, Nova). Use when someone wants a photo animated or brought to life, a Higgsfield-style camera preset, a Ken Burns, parallax or 3D photo effect, a reel or slideshow of moving stills, or the camera part of a video prompt.
---

# cine-studio

One photo becomes a short shot that looks filmed: the camera pushes in, rises, swings round the
subject or zooms into the eyes, with real parallax between near and far, motion blur, depth of
field, a colour look and optional effects. Everything runs here on the CPU, with open models; no
credits and no upload.

What it cannot do: make people or things act. Nobody walks, talks or blinks; only the camera,
light and particles move. When the person wants action, write the camera part with `prompt` (below)
for a generative model, and ask before anything that costs credits.

## Quick start

```bash
CS=~/.claude/skills/cine-studio/scripts/cinestudio.py     # wherever this skill is installed
python3 $CS doctor                         # models ready? first use downloads about 490 MB of models to ~/.cache/cine-studio
python3 -m pip install opencv-python-headless   # only if doctor says OpenCV (cv2) is missing
python3 $CS suggest photo.jpg              # moves that suit this photo, with the reason
python3 $CS render photo.jpg --preset dolly_in --look cinematic --fx dust_motes --size 16:9 --out shot.mp4
python3 $CS render photo.jpg --preset arc_right --quality draft --out try.mp4       # quick half-size preview
python3 $CS gallery photo.jpg --group Orbit --out orbit/   # many moves side by side: clips, contact sheet, page
python3 $CS reel shots.json --out reel.mp4                 # several shots, transitions and music
python3 $CS prompt dolly_zoom_out --model kling --subject "a man on a rooftop at night"
python3 $CS presets | looks | effects      # what exists (also references/presets.md, references/effects.md)
```

`render` writes the MP4 (H.264, CRF 17, yuv420p, fast start) and a poster JPEG from the middle of
the shot. `--size` takes 16:9, 9:16, 1:1, 4:5, 21:9, 720p, 1080p, 4k or WxH; `auto` follows the
photo. `--dur` sets seconds, `--fps` 24/30/60, `--intensity` scales the move (0.5 = half),
`--target` aims at `face`, `eyes`, `mouth`, `center` or `x,y` (0-1); by default moves aim where a
viewer looks first (a face, or the head of a person or animal) and keep it in the upper part of the
frame. The first run on a photo
analyses it (depth, cut-out, layers, fills; 30-90 s) and caches the result, so later shots of the
same photo start at once.

## Choose the move by what the shot must do

| The shot should | Moves | Why it works |
|---|---|---|
| Draw the viewer in, a moment of realisation | `dolly_in`, `steadicam_push`, `face_punch` | A physical approach; a Steadicam-style approach drives viewers' motor response more than a dolly or zoom |
| Reveal the place, end a sequence | `dolly_out`, `crane_up`, `aerial_pullback`, `pull_through` | Widening the field shows context and scale |
| Unease, shock, vertigo | `dolly_zoom_in`, `dolly_zoom_out`, `vertigo_spiral` | Perspective changes while the subject's size does not |
| Make someone look strong | `hero_rise`, `crane_down` | Both end low, looking up; low angles read as more dominant |
| Energy, a beat, a reaction | `crash_zoom_in`, `snap_zoom`, `whip_pan_left`, `impact`, `reveal_flash` | Fast moves with motion blur |
| Calm: memories, titles, quotes | `breathe`, `drift`, `static` with particles | Alive without calling attention to the camera |
| Show depth in a landscape | `drift`, `drone_rise`, `truck_left`, `hyperlapse` | Near things slide past far ones |
| Documentary, being there | `handheld`, `body_cam`, `follow`, `shaky` | Point-of-view movement raises presence and arousal |
| Hero moment round a subject | `arc_left`, `arc_right`, `orbit_swing`, `bullet_time` | Curving round the subject separates it from the place |
| Products | `turntable`, `slide_lock`, `shallow_push`, `rack_focus_back` | Slow, controlled, focus does the work |
| Pass through something | `push_through` (needs a foreground layer), `fpv_dive`, `fpv_flyby` | The near layer rushes past |
| Toy-like world | `miniature` | Tilt-shift blur and saturation |
| Eyes or mouth close-up | `eyes_in`, `mouth_in` (need a visible face) | Aims at the face's landmarks |

Sources and more on each move: `references/camera-language.md`. All 68 moves, with their
equivalents in other tools: `references/presets.md`. Higgsfield-style names work too:
`--preset "bullet time"`, `"crash zoom in"`, `"360 orbit"`, `"fpv drone"`.

## Rules for shots that look filmed

1. **One move per shot, 3-6 seconds.** Join shots in a reel instead of stacking moves.
2. **The photo limits the move.** The renderer frames up to 1.3x tighter so no edge shows; if a move
   needs more, it scales the move down and says so in the log. For the full move add
   `--outpaint 0.12` (paints extra picture round the photo) or accept the smaller move.
3. **Pick photos with depth**: a clear subject, something in front or behind. Flat pictures (a wall,
   a document, a screenshot) give little parallax: use `zoom_in`, `breathe` or effects.
4. **Use a big enough photo**: at least the output width (1920 px for 1080p). Fly-ins magnify it.
5. **Face moves need a face.** `eyes_in`, `mouth_in` and `face_punch` fall back to the subject when no
   face is found; `suggest` only offers them when there is one.
6. **Vertical (9:16)** crops the sides: keep the subject near the centre, or choose `--target`.
7. **Frame rate**: 24 for a film feel, 30 by default, 60 for fast moves.
8. **Light flashes** stay at three a second or fewer (photosensitive viewers).
9. **Check before you deliver**: run the `video-render-quality` check
   (`bash <that skill>/scripts/qa.sh shot.mp4 qa/`), look at its contact sheet and at a few
   full-size stills, and fix what looks wrong.

## Looks and effects

`--look NAME` grades the whole shot; `--fx a,b,c` adds effects. Full list:
`references/effects.md`. Combinations that work:

| Mood | Look and effects |
|---|---|
| Warm memory, wedding, family | `--look film_warm --fx dust_motes,leaks_soft,grain_fine` |
| Golden evening | `--look golden_hour --fx haze_warm,bloom,dust_motes` |
| Blockbuster | `--look teal_orange --fx letterbox,halation,grain_fine` |
| Old film | `--look vintage_70s --fx gate_weave,flicker,dust,grain` |
| Home video | `--look vhs --fx vhs,scanlines` |
| Night city | `--look neon_night --fx bokeh,bloom_strong,chroma` |
| Winter | `--look cold_vision --fx snow,fog` |
| Drama | `--look noir --fx grain,vignette_strong` or `--look moody --fx embers,god_rays` |

Particles (snow, rain, embers, petals, dust motes, fireflies, bokeh, sparkles) live in 3D: they pass
behind nearer parts of the scene and blur with distance from the focus.

## Reels

```json
{"size": "9:16", "look": "film_warm", "transition": "crossfade", "music": "song.mp3",
 "shots": [{"photo": "a.jpg", "preset": "dolly_in", "dur": 4, "fx": ["dust_motes"]},
           {"photo": "b.jpg", "preset": "arc_right", "transition": "whip"},
           {"photo": "c.jpg", "preset": "auto"}]}
```

`python3 $CS reel shots.json --out reel.mp4`. Transitions: crossfade, dissolve, flash, dip, whip,
zoom, blur, wipe, slide, circle, radial, pixel, cut. Music fades out at the end and is normalised to
-14 LUFS. `"preset": "auto"` picks the best suggestion for that photo. Paths are relative to the
JSON file. A shot's `transition` is the one into the next shot. Vary the moves; end on a calm or
widening shot.

## Camera wording for AI video models

`python3 $CS prompt PRESET --model MODEL --subject "..." --action "..." --scene "..." [--json]`
writes the same move in each model's own camera language: MiniMax Hailuo bracket commands,
Kling `camera_control` values, LTX camera presets and LoRAs, Wan 2.1 camera LoRAs with their trigger
words, and wording for Veo, Seedance, Nova and generic prompts. `--model all` prints every one.
Syntax and sources: `references/model-prompting.md`.

- These models cost credits through vidIQ and similar tools. Before any call that costs credits,
  tell the person the total and ask "This costs [total] credits. Proceed?" and wait.
- Free routes need a GPU: Hugging Face Spaces on ZeroGPU run LTX-2 with its camera LoRAs within a
  free account's daily allowance; the Wan 2.1 LoRAs need a GPU machine. See the same reference.
- Animating a person's photo with an online model sends the photo out: ask first.

## Honest limits (tell the person)

- Only the camera, light and particles move; for motion of people or things, use a generative model.
- A camera move reveals a little of what the photo hides. Those areas are filled in by a model
  (LaMa); big orbits and fly-throughs show more filled area. Keep orbits small or use `--outpaint`.
- Hair, fur, glass, smoke and thin railings can show soft halos at the cut-out's edge.
- CPU only. On 4 cores a 5-second 1080p shot took 1¼ to 5½ minutes (fast moves with motion blur take
  longest), plus about a minute the first time a photo is analysed, with up to about 3 GB of memory.
  `--quality draft` previews at half size, about 3-4 times faster.

## How it works, briefly

Depth Anything V2 Small estimates depth, IS-Net cuts out the subject and YuNet finds faces. The
photo becomes layers (foreground, subject, background and a backdrop behind steps in depth), and
LaMa fills what each layer hides. A virtual pinhole camera moves through the layers: every output
ray finds the first surface it hits, layers are composited back to front, and where a move pulls a
step in depth apart the backdrop shows through. Framing is checked over the whole shot so no edge
of the photo shows. Then motion blur from sub-frames, depth of field, effects, the look, and the
encode. Details and the maths: `references/how-it-works.md`.

## Licences and privacy

- Models, downloaded on first use with checksums: Depth Anything V2 Small (Apache-2.0), IS-Net
  (Apache-2.0), LaMa ONNX (Apache-2.0), YuNet (MIT). Do not swap in Depth Anything V2 Base or
  Large: they are CC BY-NC (non-commercial).
- Photos are processed on this machine. Analyses are cached in `~/.cache/cine-studio/scenes`;
  delete that folder to remove them. Do not commit people's photos or renders to a public repo.

## Files

| Path | What it is |
|---|---|
| `scripts/cinestudio.py` | The command line: render, gallery, reel, prompt, suggest, analyze, doctor, selftest, docs |
| `scripts/cs_presets.py` | The 68 moves: keyframed camera tracks, eases, time ramps, and their names in other tools |
| `scripts/cs_render.py` | Plans a shot: framing, fitting inside the photo, shake, motion blur, encoding |
| `scripts/cs_camera.py` | The 3D camera, ray marching, layer compositing, depth of field |
| `scripts/cs_analyze.py` | Depth, cut-out, faces, layers and fills |
| `scripts/cs_fx.py` | Looks, particles, light and film effects |
| `scripts/cs_prompt.py` | Camera wording for AI video models |
| `scripts/cs_models.py` | Model downloads (checksummed) and ONNX sessions |
| `references/` | presets.md and effects.md (generated by `cinestudio.py docs`), camera-language.md, model-prompting.md, how-it-works.md, research.md |
| `examples/reel.json` | A reel spec to copy |

After changing presets or effects, run `python3 $CS docs` to rebuild the two generated references,
and `python3 $CS selftest` (renders five kinds of move on a synthetic scene, writes a prompt for every model, and
checks each result).
