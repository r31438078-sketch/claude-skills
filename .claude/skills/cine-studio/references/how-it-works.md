# How cine-studio renders a camera move from one photo

The method is depth-image-based rendering with layers, the family of techniques behind "3D photo"
effects. One photo has no information about what its near objects hide, so the work is in (1)
separating the photo into layers at depth steps, (2) filling what each layer hides, and (3) rendering
each layer from the new viewpoint without tearing, doubling or smearing. The research behind each step
is in `research.md`.

## 1. Analysis (`cs_analyze.py`, cached per photo)

1. **Resize** so the long side is at most `--max-side` (2048).
2. **Depth**: Depth Anything V2 Small (ONNX, input short side 518) gives relative inverse depth
   (disparity), normalised to 0-1 with 1 nearest.
3. **Cut-out**: IS-Net gives a soft matte of the main subject. It is used only if its share of the
   picture is between 0.5 and 80 percent and the subject is not behind its surroundings. Without a
   usable matte, a clear step in depth (Otsu threshold with good separation) stands in for it.
4. **Faces**: YuNet finds faces and five landmarks (eyes, nose, mouth corners) for face moves.
5. **Layers**, front to back:
   - `foreground`: parts clearly nearer than the subject (disparity above the subject's median plus
     0.12), outside it, at least 0.2 percent of the picture each. A near part that touches the subject
     (a hand, a shoulder the matte missed) joins the subject instead.
   - `subject`: the matte.
   - `background`: everything, with the hole behind each layer in front filled.
   - `backdrop`: only when the background has its own steps in depth (a ridge in front of far hills).
     Steps are where disparity changes by more than 0.05 within 1.2 percent of the picture. A band on
     the near side of each step, 6 percent of the picture wide, is filled with LaMa and given the far
     side's depth (grey erosion of disparity). It is seen only through openings in the background (5).
6. **Filling**: the hole behind each layer covers its whole soft edge (alpha above 0.04, grown by 0.8
   percent) so no fringe of the subject stays behind. The hole is blanked before LaMa sees it. Large
   or scattered holes are filled in about 2 x 2 overlapping windows and blended with Hann weights.
   Depth under a hole is filled by push-pull interpolation from its surroundings.
7. **Colour of soft edges**: inside a layer's soft edge the colour is un-mixed from the fill behind
   it, `fg = (I - (1 - a) * bg) / a`, so hair does not carry a halo of the old background.

The scene is saved as `scene.npz` (8-bit colour and alpha, 16-bit disparity per layer) with
`scene.json` and previews (`depth.png`, `matte.png`, `layers.jpg`).

## 2. The camera (`cs_camera.py`)

- Disparity d becomes depth Z = 1 / (d (1/z_near - 1/z_far) + 1/z_far) with z_near = 1, z_far = 14.
- The photo camera is a pinhole with a 50 degree horizontal field of view at the origin, looking
  down +z (OpenCV axes: x right, y down). Moves are measured in units of the subject's depth z_s,
  so a dolly of 0.28 means 28 percent of the way to the subject, whatever the photo's scale.
- A camera has a centre C, a rotation from yaw, pitch and roll, and a focal length f. "Look-at"
  moves solve yaw and pitch so the subject stays at its original place in the frame.
- Each layer's depth is cleaned before use: a cut-out takes depth only from its solid core (alpha
  above 0.9, eroded), clipped to the core's 1st-99th percentile, extended past its edge by push-pull,
  then lightly blurred (0.4 percent of the picture). This keeps the background's depth from leaking
  into the edge of a person.

## 3. Rendering a frame: first-hit ray marching

For each layer and each output pixel on a coarse grid (every 4 pixels):

1. Cast the ray C + s R (u, v, 1).
2. March in 36 equal steps of inverse depth across the layer's own depth range (from 1.5 percent
   nearer than its nearest point, but never behind the camera, to 1.5 percent beyond its farthest).
   At each step project the ray point into the photo and compare its depth with the layer's depth
   there. The first step where the ray is behind the surface brackets the hit.
3. Refine with 6 bisection steps. The result is the photo position (px, py) the ray sees and its
   camera depth s.
4. Upsample the coarse maps to full size (bilinear) and sample the layer's colour and alpha with
   `cv2.remap`. Rays that miss a cut-out stay transparent.

Taking the first hit (rather than a fixed-point inverse warp) keeps a nearer part of a layer in front
of a farther part of the same layer, so depth steps inside a person stretch slightly instead of
tearing or showing double.

**Opening walls.** Where a move pulls a step in depth apart, the ray lands on a steep "wall" and a
few photo pixels are smeared across many output pixels. For each grid point the renderer computes
the Jacobian J of (px, py) with respect to output position and its smallest singular value
sigma_min, and compares it with the scale a flat surface facing the camera would have there,
m = f Z_src / (f0 s). The stretch ratio is R = 1 / (m sigma_min); R is about 1 on ordinary surfaces.
The foreground and background layers become transparent where R rises from 2.6 to 4 (smoothstep),
and the filled layer behind shows through. The subject layer never opens (a hole in a person is worse
than a slight stretch).

**Compositing.** Layers are composited back to front with premultiplied colour:
out = c_layer + out (1 - a_layer). Cut-outs fade out as the camera comes within 0.35 z_s of them
(fully gone at 0.08 z_s; `push_through` uses 0.4 to 0.02) so a fly-through passes cleanly.

## 4. Planning a shot (`cs_render.py`)

- **Tracks.** A preset is a set of keyframed tracks (x, y, z, yaw, pitch, roll, zoom, aim, focus) with
  an ease per segment (linear, smooth, smoother, in, out, in3, out3, expo_in, expo_out, back, hold,
  cruise) and an optional time ramp (bullet, accelerate, decelerate, steps). `--intensity` scales the
  translation and rotation tracks and the zoom's departure from 1.
- **Point of attention.** Where a viewer looks first: a face inside the subject if YuNet finds one;
  otherwise, when the top of the subject's largest piece is narrow (a head above a body, an animal's
  head above a blanket), the middle of its top 15 percent; otherwise the subject's centre. Zooms and
  pushes aim there unless `--target` says otherwise.
- **Framing.** The first frame covers the output with the photo and centres on the subject where the
  photo allows. A subject too tall for the frame is framed so its point of attention sits about a third
  of the way down, keeping the head in the picture. When the fit below has to frame much tighter (a
  vertical shot from a landscape photo sees the photo's full height, so it starts centred), the framing
  is chosen again for the tighter window if the point of attention would be leaving the picture (the
  fit may then get up to a quarter tighter) or would sit close to its edge (only if that costs little).
  Moves that keep the subject in place solve the look-at angles every frame.
- **Staying inside the photo.** At quarter size and 9 times along the shot, the renderer measures how
  much of the frame would show beyond the photo's edge (for the background), or a cut-out's cut edge
  (alpha above 0.5 at the border). A binary search finds the smallest extra zoom (up to 2.4x) that
  keeps every frame covered. If that exceeds `--max-crop` (1.3), the move is scaled to 85, 70, 55 or
  40 percent until it fits. `--outpaint` extends the photo first, so bigger moves fit.
- **Shake, bob and impact.** Handheld presets add smooth value noise to yaw, pitch and roll (and a
  walking bob at 1.8 Hz); `impact` adds a damped ring at the moment of the hit. Seeded, so renders
  repeat exactly.
- **Rigs.** `body_cam` and `follow` move the subject layer with the camera (as if mounted on the
  subject) while the world moves; `float` lifts the subject and draws a soft shadow.
- **Motion blur.** Each frame is the average of sub-frames over the shutter interval (0.5 of the frame
  time by default, 180 degrees). The number of sub-frames (1 to 32) follows the 95th percentile of
  on-screen motion, so slow moves cost nothing extra.
- **Depth of field.** Per layer, the circle of confusion is |1 - focus / depth| x aperture x 1.1
  percent of the frame height, drawn from a stack of blurs (0, 1.5, 3, 6, 12, 24 px) and blended
  between neighbouring levels. Tilt-shift uses a horizontal band instead of depth.

## 5. Effects and looks (`cs_fx.py`)

Order on every frame:

1. Scene effects that use depth: fog and haze (by depth), particles (placed in 3D in front of the
   photo camera, projected with the moving camera, hidden behind nearer scene depth, softened by their
   distance from the focus), the light sweep, god rays, the depth scan.
2. Optics: bloom, halation (red glow round highlights), chromatic aberration, speed lines, zoom blur.
3. Stylise and grade: the look sets exposure, white balance, an S-shaped contrast curve, saturation (or
   monochrome and duotone), split toning of shadows and highlights, and faded blacks. The painting and
   comic looks use edge-preserving (bilateral) filters; the sketch look uses a dodge blend.
4. Vignette and light leaks.
5. Film stock: gate weave, flicker, dust and scratches, grain (luma-weighted), VHS, scanlines, glitch.
6. Frame: flashes (at most three a second) and the 2.39:1 letterbox.

## 6. Encoding

Frames go to ffmpeg as raw RGB through a pipe: libx264, CRF 17 (draft: CRF 22, veryfast), yuv420p,
`+faststart`, the requested frame rate. A poster JPEG is taken from the middle frame. Reels join shots
with ffmpeg `xfade` and add music with a fade-out and loudness normalised to -14 LUFS.

## 7. Adding a move

Add an entry to `PRESETS` in `cs_presets.py` with `P(label, group, description, use, tracks, ...)`.
Tracks use `K((t, value, ease), ...)` with t from 0 to 1 and values in units of z_s (positions),
degrees (angles) or a factor (zoom). Useful flags: `look=True` (keep aiming at the subject),
`vertigo=True` (counter-zoom to hold the subject's size), `shake`, `bob`, `impact`, `rig`, `whip`,
`lens='fisheye'`, `tiltshift`, `aperture`, `focus_on`, `near_fade`, `time`, `fx`, `target`, and the
names in other tools (`phrase`, `hailuo`, `kling`, `ltx`, `nova`, `remade`). Then run
`cinestudio.py docs` and `cinestudio.py selftest`, and render the new move on two or three real photos
with `gallery` to check it.

## Performance

Measured on 4 CPU cores: at 960x540 most moves take 0.13-0.5 s a frame; at 1920x1080, 0.5-2.2 s a
frame, so a 5-second shot at 30 fps takes 1¼ to 5½ minutes. Fast moves cost most, because motion blur
needs more sub-frames. Analysing a photo at 2048 px takes 30-90 s once and is cached; memory peaks at
about 3 GB.
