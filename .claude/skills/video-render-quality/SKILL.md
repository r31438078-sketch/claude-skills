---
name: video-render-quality
description: Gets the best final quality out of any video render. Picks the right engine (HyperFrames, Remotion, raea, Manim, ffmpeg, or a paid generative model such as Seedance, Veo or MiniMax for photoreal footage), sets delivery export settings, normalises loudness, and checks the file (specs, black or frozen frames, silences, loudness, contact sheet) before calling it done. Use whenever a video is about to be rendered, exported, encoded or delivered, or the user asks for the best, sharpest or professional-quality video.
---

# Video render quality

Plan the format, render at the engine's best setting, master the audio, then
check the actual file. A video is done only after step 5 passes.

The check script is in `scripts/` next to this file.

## 1. Pick the engine

| The video is mostly | Use |
|---|---|
| Motion graphics, explainers, kinetic type, captions, promos (HTML, CSS, GSAP) | HyperFrames (`hyperframes` skills; GSAP skills for the animation) |
| React or data-driven scenes, templated batches, charts | Remotion (`remotion` skills) |
| GPU 3D, cinematic camera moves, particles, shaders | raea (`raea` skill) or three.js |
| Equations, graphs, physics or physiology curves | Manim (`manimce-best-practices`) |
| Real footage: cutting, joining, audio, burning in captions | ffmpeg (`ffmpeg`, `video-edit` skills) |
| Photoreal or cinematic footage, real-looking people and places (Seedance-like) | A generative model: section 1a |

Mixing is normal: render parts in their best engine, then join them with ffmpeg.

## 1a. Photoreal AI footage

Realistic people, places and camera moves need a generative video model.
HyperFrames, Remotion and raea cannot draw them, and without a GPU open models
(LTX, Wan) cannot run here.

1. Model, through vidIQ `vidiq_generate_video` (December 2026; check
   `vidiq_generation_models_list` for current models and prices):
   `seedance-2.5` (720p, 4-30 s) or `seedance-2` (up to 1080p, 4-15 s) for
   Seedance quality; `veo-3.1` (up to 1080p, 4/6/8 s) for photoreal scenes with
   sound; `minimax-h3` (768p or 2k, 4-15 s), the default; `kling-4.5` (1080p,
   up to 45 s); `happywan` for one continuous take up to 30 s. `ai-video-gen`
   covers other paid APIs when the user has their own keys.
2. Write the prompt before paying: `sd25-pe` for Seedance 2.5, `video-prompting`
   for the others. Subject, action, setting, camera and lens, light, style and
   sound; one action per shot.
3. Keep people and products consistent: make a character sheet or a start frame
   first (`video-prompting` has character-sheet prompts), get it approved, and
   pass it as `startFrameUrl` or `ingredients`. Use the user's own photo when
   they give one.
4. Quote, then draft cheaply: `quoteOnly: true` for the whole plan, tell the
   user the total and wait for a yes. Preview one scene, then make the rest.
   Retake only the shot that needs it (`credit-saver`).
5. Finish here: join the clips and add titles, captions, voice and music with
   ffmpeg or HyperFrames, then master and check them with steps 4 and 5.

For medical or procedural teaching, check every generated shot for anatomical
and procedural accuracy. Where accuracy matters more than realism, use
diagrams or animation (HyperFrames, Manim) or verified real footage.

## 2. Decide the format first

- Shape: 16:9 at 1920x1080 (or a 3840x2160 master), 9:16 at 1080x1920 for
  Shorts, Reels and TikTok, 1:1 at 1080x1080 for feeds.
- Frame rate: 30 for explainers and talking, 60 for fast motion or screen UI,
  24 for a film look. Keep one rate from render to final file.
- Text: keep it inside the centre 90% of the frame. On vertical video keep it
  out of the bottom 20%, where app buttons sit. Make text at least about 1/25
  of the frame height, with contrast of at least 4.5:1.
- Safety: never more than 3 flashes per second (WCAG 2.3.1), to protect
  people with photosensitive epilepsy.
- Audio: 48 kHz. Plan captions from the start: a sidecar `.srt` or `.vtt` file,
  or burned in for social video.

## 3. Render at delivery quality

```bash
npx hyperframes render --quality delivery --fps 60 -o final.mp4   # draft while iterating
npx remotion render <entry> <comp-id> final.mp4 --codec=h264 --crf=16
raea render piece.tsx -o final.mp4 --quality master               # --quality high for film
manim -qh scene.py Scene                                          # 1080p60; -qk for 2160p
```

HyperFrames also takes `--resolution 4k`, which supersamples a 1080p
composition, and `--chroma-subsampling 444` for thin coloured text. Many
players cannot decode 4:4:4, so keep a 4:2:0 copy for delivery. A lower CRF
means higher quality and bigger files. 16-18 looks visually lossless for most
content.

## 4. Master the final file with ffmpeg

Use this when joining parts, adding music or voice, or preparing a platform
upload:

```bash
ffmpeg -i in.mp4 -c:v libx264 -preset slow -crf 17 -profile:v high -pix_fmt yuv420p \
  -movflags +faststart -af loudnorm=I=-14:TP=-1.5:LRA=11 -c:a aac -b:a 320k -ar 48000 final.mp4
```

- Loudness targets: about -14 LUFS for YouTube and social, -16 LUFS for
  podcasts, -23 LUFS for EBU R128 broadcast. For exact results run loudnorm
  twice: measure with `print_format=json`, then apply the measured values.
- Use `-c:v copy` when only the audio changes. Every extra encode loses quality.
- For an archive master use ProRes 422 HQ (`-c:v prores_ks -profile:v 3`, `.mov`).
- For the web add a WebM copy if needed: `-c:v libvpx-vp9 -crf 30 -b:v 0 -c:a libopus`.

## 5. Check the file before calling it done

```bash
bash scripts/qa.sh final.mp4 qa/
```

It prints codec, size, frame rate, pixel format and duration; black or frozen
stretches; silences; integrated loudness and true peak. It also writes
`qa/contact-sheet.png`: 12 frames spread over the whole video.

Then:
1. Look at the contact sheet, and at full-size stills of key moments
   (`ffmpeg -ss 12.5 -i final.mp4 -frames:v 1 still.png`). Check that text fits,
   nothing overlaps or is cut off, and nothing is blank.
2. Compare the specs with the plan in step 2. Black, frozen or silent stretches
   must be intended.
3. Check that captions exist and are in sync, if planned.
4. View a 360-pixel-wide copy to make sure text still reads on a phone.

Fix and render again if any check fails. Do not report "looks good" without
having looked at frames.

## 6. Deliver

Give the file path and one line of specs, for example "1920x1080 60 fps H.264
CRF 17, AAC 320k, -14.1 LUFS, 2:14". Add any trade-off you made.
