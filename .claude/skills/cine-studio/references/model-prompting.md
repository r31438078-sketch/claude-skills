# Camera wording for AI video models

`python3 cinestudio.py prompt PRESET --model MODEL --subject "..." --action "..." --scene "..." --style "..." [--json]`
turns any of the 68 moves into the camera language a video model was trained on. The result has the
prompt, the parameters to send (for models with camera fields) and notes. `--model all` prints every
model. Paid models cost credits: tell the person the total and ask before any call.

## Rules that hold for every model

- One camera move per shot, named with the model's own words. Vague words ("make it dynamic") give
  random drift ([Hailuo cheat sheet](https://hailuoai.video/pages/blog/camera-movement-prompt-cheatsheet)).
- Write the subject, what it does and where, then the camera, lens and light, then style. For
  image-to-video add a stability line; cine-studio adds "The subject keeps the same face, body and
  clothes throughout; lighting stays constant; no warping."
- A zoom is a lens change (flat, no parallax); a push or dolly moves the camera (near and far shift at
  different speeds). Both Hailuo's guide and Google's Veo guide draw this distinction
  ([Veo prompt guide](https://docs.cloud.google.com/gemini/platform/models/video/video-gen-prompt-guide)).
- Start from the person's own photo for people and products; describe what is in it rather than
  inventing a different look.

## MiniMax Hailuo (Director models)

Camera moves go in square brackets, typed exactly: `[Truck left]`, `[Truck right]`, `[Pan left]`,
`[Pan right]`, `[Push in]`, `[Pull out]`, `[Pedestal up]`, `[Pedestal down]`, `[Tilt up]`,
`[Tilt down]`, `[Zoom in]`, `[Zoom out]`, `[Shake]`, `[Tracking shot]`, `[Static shot]`.

- Commas inside one bracket mean "at the same time": `[Truck left, Pan right]`.
- Separate brackets mean "in this order"; put each where its action is in the sentence.
- Up to three movements combined
  ([fal.ai T2V-01-Director schema](https://fal.ai/models/fal-ai/minimax/video-01-director); the
  [Hailuo cheat sheet](https://hailuoai.video/pages/blog/camera-movement-prompt-cheatsheet) adds that
  every extra move raises the chance of a wobbly result: one or two read cleaner).

cine-studio maps each move to these commands, for example `arc_left` to
`[Truck left, Pan right, Tracking shot]` and `dolly_zoom_out` to `[Pull out, Zoom in]`. `yoyo_zoom`
uses separate brackets in sequence.

## Kling `camera_control`

```json
{"camera_control": {"type": "simple", "config": {"horizontal": 0, "vertical": 5, "pan": 0, "tilt": 0, "roll": 0, "zoom": 0}}}
```

Types: `simple` (use `config`), or the fixed moves `down_back`, `forward_up`, `right_turn_forward`,
`left_turn_forward`. Fields, as ComfyUI's Kling node documents them
([Kling Camera Controls](https://docs.comfy.org/built-in-nodes/partner-node/video/kwai_vgi/kling-camera-controls)):

| Field | Negative | Positive |
|---|---|---|
| `horizontal` | camera moves left | moves right |
| `vertical` | moves down | moves up |
| `pan` | turns down (rotation in the vertical plane) | turns up |
| `tilt` | turns left (rotation in the horizontal plane) | turns right |
| `roll` | rolls counter-clockwise | clockwise |
| `zoom` | narrower view (closer) | wider view |

Note the swap: Kling's `pan` turns the camera up or down and its `tilt` turns it left or right. At
least one value must be non-zero. cine-studio writes a single non-zero value between -10 and 10;
third-party guides give that range and say `simple` takes only one non-zero field, but this was not
confirmed against Kling's own reference, so check it for the model in use. Kling has no forward
move in `simple` mode: approaches map to `zoom` (a lens change), so cine-studio also describes the
dolly in the prompt. Not every Kling model and mode accepts camera control.

## LTX (Lightricks)

**LTX-2.5 Pro presets** (hosted, for example on Runware): `settings.cameraMovement` takes one of
eight values, in four groups: dolly (`dolly_in`, `dolly_out`, `dolly_left`, `dolly_right`), jib
(`jib_up`, `jib_down`), `static`, and `focus_shift` (racks focus between subjects). Compound moves,
such as a crane up with a pull back, go in the prompt as prose
([Runware LTX-2.5 Pro camera guide](https://runware.ai/docs/models/lightricks-ltx-2-5-pro/guides/camera-movement)).

**Open weights**: Lightricks publishes camera-control LoRAs for the LTX-2 19B model on Hugging Face,
used with the model on a GPU (for example a ZeroGPU Space):

| Move | LoRA |
|---|---|
| `dolly_in` | `Lightricks/LTX-2-19b-LoRA-Camera-Control-Dolly-In` |
| `dolly_out` | `Lightricks/LTX-2-19b-LoRA-Camera-Control-Dolly-Out` |
| `dolly_left` | `Lightricks/LTX-2-19b-LoRA-Camera-Control-Dolly-Left` |
| `dolly_right` | `Lightricks/LTX-2-19b-LoRA-Camera-Control-Dolly-Right` |
| `jib_up` | `Lightricks/LTX-2-19b-LoRA-Camera-Control-Jib-Up` |
| `jib_down` | `Lightricks/LTX-2-19b-LoRA-Camera-Control-Jib-Down` |
| `static` | `Lightricks/LTX-2-19b-LoRA-Camera-Control-Static` |

Lightricks also publishes `LTX-2.5-22b-LoRA-Cinemagraph` (still scene, one moving element) and
`LTX-2.5-22b-LoRA-Slow-Motion-Control`.

## Wan 2.1 camera and effect LoRAs (Remade-AI, Apache-2.0)

Load the LoRA on its base model (`Wan-AI/Wan2.1-...`) and start the prompt with its trigger phrase,
written exactly; repeat it where the move happens. Image-to-video LoRAs take the person's photo as
the first frame. Source: the model cards in the
[Remade-AI Wan2.1 14B 480p I2V LoRA collection](https://huggingface.co/collections/Remade-AI/wan21-14b-480p-i2v-loras-67d0e26f08092436b585919b)
and each repository's card.

| LoRA | Trigger phrase | Base | cine-studio moves |
|---|---|---|---|
| `Remade-AI/360-Orbit` | `0rb4it 360 degree orbit` | I2V-14B-480P | `orbit_swing` |
| `Remade-AI/Arc_shot` | `34Ar2c arc the camera moves in a smooth curve around` | I2V-14B-480P | `arc_left`, `arc_right` |
| `Remade-AI/Cakeify` | `c4k3 cakeify it` | I2V-14B-480P | - |
| `Remade-AI/Car-chase` | `c4r ch4s3 car chase` | I2V-14B-480P | `road_rush` |
| `Remade-AI/Crane-down` | `cr4n3 crane down camera motion` | I2V-14B-480P | `crane_down` |
| `Remade-AI/Crane_over_the_head` | `cr4n3 crane over the head movement` | I2V-14B-480P | `crane_over` |
| `Remade-AI/Crane_up` | `cr4n3 crane up effect` | I2V-14B-480P | `crane_up` |
| `Remade-AI/Crash-zoom-in` | `cr34sh crash zoom in effect` | I2V-14B-480P | `crash_zoom_in` |
| `Remade-AI/Crash-zoom-out` | `cr34sh crash zoom out effect` | I2V-14B-480P | `crash_zoom_out` |
| `Remade-AI/Dolly-Effect` | `d011Ye33ect dolly effect` | I2V-14B-480P | `dolly_zoom_in`, `dolly_zoom_out` |
| `Remade-AI/Electrify` | `e13c7r1c electricity effect` | I2V-14B-480P | - |
| `Remade-AI/Explode` | `3xp105ion huge explosion` | I2V-14B-480P | - |
| `Remade-AI/Eye-Close-Up` | `3y3_cl053 eye extreme close up` | T2V-14B | `eyes_in` |
| `Remade-AI/Film-Noir` | `f11m_n01r film noir, black and white video` | T2V-14B | - |
| `Remade-AI/Hero-run` | `4ct3ion Action Run` | I2V-14B-480P | - |
| `Remade-AI/Inflate` | `infl4t3 inflates it` | I2V-14B-480P | - |
| `Remade-AI/matrix-shot` | `b4ll3t t1m3 bullet time shot` | I2V-14B-480P | `bullet_time` |
| `Remade-AI/Robot-Face-Reveal` | `r8b8t1c robotic face reveal` | I2V-14B-480P | - |
| `Remade-AI/Rotate` | `r0t4tion 360 degrees rotation` | I2V-14B-480P | - |
| `Remade-AI/Squish` | `sq41sh squish effect` | I2V-14B-480P | - |
| `Remade-AI/Tiny-Planet-Fisheye` | `Little planet view fisheye lens` | T2V-14B | `fisheye_push` |
| `Remade-AI/Ultra-Wide` | `u1tr4_w1d3, ultra wide angle shot` | T2V-14B | - |
| `Remade-AI/Vintage-VHS` | `vh5_c4m3r4 old VHS style` | T2V-14B | - |

The effect LoRAs (Squish, Inflate, Cakeify, Explode, Electrify, Robot-Face-Reveal) and Hero-run (the
subject runs like an action hero) change the subject itself; they are listed for completeness and no
camera move maps to them.

## Google Veo

Plain cinematographer's language works best: angle ("eye-level shot", "low-angle shot", "high-angle
shot", "POV shot", "aerial shot or drone shot"), movement ("dolly out", "truck right", "pedestal up",
"slow zoom in", "crane shot", "arc shot", "whip pan", "handheld camera shot"), lens and optics
("wide-angle lens", "telephoto lens", "shallow depth of field"). Google's guide separates dolly (the camera moves) from zoom (focal length changes)
and warns that some advanced lens terms are not officially supported
([Veo prompt guide](https://docs.cloud.google.com/gemini/platform/models/video/video-gen-prompt-guide)).
Veo also generates sound: cine-studio's note suggests an "Ambient sound:" line.

## Amazon Nova Reel

Nova Reel recognises a fixed list of camera keywords: aerial or FPV drone shot, arc or orbit shot,
clockwise and counter-clockwise rotation, dolly in and out, pan left and right, whip pan, pedestal up
and down, static or fixed shot, tilt up and down, whip tilt, track left and right, zoom in and out,
and the speed terms slow motion, time-lapse, hyperlapse, walklapse and spacelapse
([Nova camera controls](https://docs.aws.amazon.com/nova/latest/userguide/prompting-video-camera-control.html)).
cine-studio puts the keyword first.

## ByteDance Seedance

Seedance reads natural-language camera description; cine-studio writes the move as a sentence with
the stability line. For a full Seedance 2.5 prompt, pass the result through the `sd25-pe` skill.

## Higgsfield

`--model higgsfield` returns the nearest Higgsfield motion preset by name (for example "Dolly Zoom
Out") plus the subject line, for people who use that app. cine-studio is an independent tool; the
names are only for finding the matching preset there.

## Free GPU routes

The open models above need a GPU. Free routes, each under the person's own account:

- **Hugging Face Spaces on ZeroGPU** (a small daily GPU allowance for signed-in users). In December
  2026, `prithivMLmods/LTX-2-LoRAs-Camera-Control-Dolly` ran LTX-2 with the Lightricks dolly
  camera LoRAs, and Lightricks' own `Lightricks/LTX-2-3` ran LTX-2.3, where the camera goes in the
  prompt. Spaces come and go: check one is running before relying on it, and ask the person before
  sending their photo to it.
- **Wan 2.1 LoRAs**: no maintained free Space for them was found. They need a GPU machine with
  enough memory for the 14-billion-parameter base model, running diffusers or ComfyUI; a notebook
  service with free GPU hours is the usual route.

None of this is needed for cine-studio's own renderer, which runs on the CPU.
