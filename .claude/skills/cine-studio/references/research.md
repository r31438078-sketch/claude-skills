# Research behind cine-studio

What was studied before building it, what it covers, and what was left out and why. The evidence on
what each camera move does to a viewer is in `camera-language.md`; the model syntax in
`model-prompting.md`; the maths in `how-it-works.md`.

## 1. What Higgsfield offers (public catalogue, December 2026)

Read from the public sitemaps of higgsfield.ai, one entry per page:

| Section | Entries | What they are |
|---|---|---|
| Motion | 65 | Named camera moves (Dolly In, Crash Zoom In, Bullet Time, 360 Orbit, FPV Drone ...) applied by generative video models; page titles name some of the models behind them (WAN 2.5, Kling) |
| Effects | 87 | Mostly changes to the subject or scene: the subject vanishes, floats, transforms, the scene breaks into cut-out layers |
| Mixed-media presets | 33 | Stylisations such as sketch, canvas, flash comic, hand paint |
| Apps | 30 | Single-purpose tools such as camera motion, zooms, new angles from one photo, storyboard shots, product end frames |

**How cine-studio covers it.** 58 of the 65 motion names resolve to a cine-studio move (`presets.md`
lists every alias). The other seven (BTS, Buckle Up, Glam, Object POV and the three time-lapses)
depend on the subject or the world changing during the shot, which a single photo cannot show: for
those, `prompt` writes the camera wording for a video model. Of the effects, cine-studio computes the
optical, film and particle kind (grain, bloom, halation, light leaks, fog, dust motes, snow, rain,
embers, flashes, glitch, VHS); effects that change the subject need a generative model. The
mixed-media stylisations correspond to looks such as `sketch`, `comic`, `painting`, `two_tone` and
`vhs`. The "new angle" apps synthesise unseen views with an image model; cine-studio moves the camera
only as far as the photo supports and scales a move down, or extends the photo with `--outpaint`,
rather than invent a different view.

cine-studio is an independent tool; Higgsfield's names are used only so people who know them can find
the matching move.

## 2. Methods

**Depth-image-based rendering (DIBR).** One colour image plus a depth map is re-projected to a new
viewpoint. Its known problems are the ones cine-studio's design answers:

- Holes appear where the new view sees what the foreground hid, mostly on the background side of a
  depth edge, so they are filled from the background, not the foreground (ETRI Journal,
  [10.4218/etrij.16.0116.0062](https://doi.org/10.4218/etrij.16.0116.0062): background-oriented
  priority for hole filling).
- Pixels in a band along depth boundaries are the ones wrongly smeared across the hole, so that band
  is marked and handled separately ([10.1002/cav.1894](https://doi.org/10.1002/cav.1894), a "depth
  boundary band map" before hole synthesis). cine-studio's `backdrop` layer is built from the same
  band on the near side of each depth step.
- A second, hidden layer behind the first supplies what disocclusions reveal: the "dual-view"
  representation with depth peeling of [10.1111/cgf.13032](https://doi.org/10.1111/cgf.13032), and
  the layered depth images of Shade et al. (SIGGRAPH 1998), which store several surfaces per pixel.
  cine-studio's layers (foreground, subject, background, backdrop) are a small, fixed version of this.

**Single-photo 3D camera moves.** "3D Ken Burns Effect from a Single Image" (Niklaus et al., ACM
Transactions on Graphics, 2019, [arXiv:1909.05483](https://arxiv.org/abs/1909.05483)) and "3D
Photography using Context-aware Layered Depth Inpainting" (Shih, Su, Kopf and Huang, 2020,
[arXiv:2004.04727](https://arxiv.org/abs/2004.04727)) showed the approach for photos: estimate depth,
separate the picture at depth edges, inpaint what is hidden, and render it from a moving virtual
camera. cine-studio follows that outline with CPU-only models and
adds what those methods leave to the user: named moves with framing that keeps the subject in place,
an automatic check that no frame shows past the photo's edge, motion blur, depth of field, looks,
effects and reels.

**Rendering a layer without tearing.** A fixed-point inverse warp was tried first and produced
doubled edges where a layer folds over itself; it was replaced by first-hit ray marching with
bisection (`how-it-works.md`, section 3). Where a move stretches a steep depth step, the renderer opens
the layer and lets the filled backdrop show through (the stretch test there).

**Camera direction.** Research on automatic cinematography (the survey of virtual film directing in
Computer Graphics Forum, [10.1111/cgf.142663](https://doi.org/10.1111/cgf.142663)) treats camera work
as a limited vocabulary of named moves chosen for what a shot must do; cine-studio's preset groups and
the `suggest` command follow that idea.

## 3. Models (all run on the CPU with ONNX Runtime)

| Job | Model | Licence | Source |
|---|---|---|---|
| Depth | Depth Anything V2 Small (Yang et al., NeurIPS 2024) | Apache-2.0 | [onnx-community/depth-anything-v2-small](https://huggingface.co/onnx-community/depth-anything-v2-small) |
| Subject cut-out | IS-Net general use (Qin et al., "Highly Accurate Dichotomous Image Segmentation", ECCV 2022) | Apache-2.0 | weights as released with rembg |
| Filling holes and edges | LaMa big-lama (Suvorov et al., WACV 2022) | Apache-2.0 | [Carve/LaMa-ONNX](https://huggingface.co/Carve/LaMa-ONNX) |
| Faces and landmarks | YuNet (2023 March) | MIT | [OpenCV Zoo on Hugging Face](https://huggingface.co/opencv/face_detection_yunet) |

Each file is pinned to a commit and checked against its SHA-256 before use (`scripts/cs_models.py`).
They download on first use (about 490 MB) to `~/.cache/cine-studio/models` and are not stored in this
repository.

## 4. Left out, and why

| Option | Why not |
|---|---|
| Depth Anything V2 Base and Large | Better depth, but licensed CC BY-NC 4.0 (non-commercial) |
| BiRefNet (lite) for cut-outs | Needed about 7 GB of memory on CPU; IS-Net needs about 1 GB and 3 s |
| A generative video model in the loop (LTX-2, Wan 2.1, CogVideoX) | Needs a GPU; cine-studio writes their camera wording and LoRA triggers instead, and lists free GPU routes |
| Paid APIs by default | Cost credits; `prompt` prepares the wording, and a person confirms any paid call |
| Fixed-point inverse warping | Tore and doubled layers that fold over themselves |
| Stretching background walls | Smeared streaks on ridges and depth ramps; replaced by the backdrop layer and opening walls |

## 5. Checks behind the numbers in SKILL.md

- Render speed and analysis time were measured on 4 CPU cores at 960x540 and 1920x1080.
- Every preset was rendered on test photos and checked frame by frame on contact sheets; problems found
  this way (white first frames, a fly-in ending too close, streaks on ridges, hard white dust motes)
  were fixed in the presets and renderer.
- `cinestudio.py selftest` renders five moves with looks and effects and compiles a prompt for every
  model; `doctor` checks the models, ffmpeg and Python packages.
