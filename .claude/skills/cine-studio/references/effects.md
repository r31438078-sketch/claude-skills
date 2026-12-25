# Looks and effects

Generated from `scripts/cs_fx.py` by `cinestudio.py docs`.

## Looks (`--look`)

| Look | What it does | Adds |
|---|---|---|
| `natural` | No grade: the photo as it is. |  |
| `cinematic` | Teal shadows and warm skin, gentle contrast. | vignette, grain_fine |
| `teal_orange` | Blockbuster teal and orange. | vignette |
| `golden_hour` | Warm late-afternoon light with a soft glow. | bloom, leaks_warm |
| `blue_hour` | Cool dusk. |  |
| `film_warm` | Warm motion-picture film: lifted blacks, halation, grain. | grain, halation, gate_weave, vignette |
| `film_cool` | Greenish-cool print film. | grain, halation, vignette |
| `bleach_bypass` | Silvery, desaturated and hard. | grain, vignette |
| `noir` | High-contrast black and white. | grain, vignette_strong |
| `silver` | Soft black and white. | grain_fine |
| `sepia` | Old brown photograph. | grain, vignette, dust |
| `vintage_70s` | Faded 1970s print. | grain, leaks_warm, vignette |
| `vhs` | 1990s home video. | vhs |
| `y2k_flash` | Early-2000s digital camera with flash, a paparazzi feel. | flash_pops, vignette |
| `pastel` | Airy, soft, washed pastel. | bloom |
| `moody` | Dark, green-shadowed drama. | vignette_strong, grain_fine |
| `neon_night` | Cyberpunk magenta and cyan. | bloom, chroma |
| `cold_vision` | Icy blue. | grain_fine |
| `ultraviolet` | Purple ultraviolet light. | bloom |
| `infrared` | False-colour infrared: foliage turns pink-white. | bloom |
| `two_tone` | Two-colour duotone. |  |
| `day_for_night` | Daylight graded to look like moonlight. | vignette_strong |
| `dreamy` | Glowing soft focus. | bloom_strong, leaks_soft |
| `comic` | Inked outlines and flat colour. |  |
| `sketch` | Pencil drawing. |  |
| `painting` | Painterly brush strokes. |  |

## Effects (`--fx a,b,c`)

| Effect | What it does |
|---|---|
| `grain` | Film grain (moves every frame). |
| `grain_fine` | Fine, subtle grain. |
| `vignette` | Darkened corners. |
| `vignette_strong` | Heavy dark corners. |
| `bloom` | Glow around bright areas. |
| `bloom_strong` | Strong dreamy glow. |
| `halation` | Red film glow around highlights. |
| `chroma` | Chromatic aberration at the edges. |
| `letterbox` | Cinema bars, 2.39:1. |
| `leaks_warm` | Warm light leaks drifting in. |
| `leaks_soft` | Soft pastel light leaks. |
| `dust` | Film dust and scratches. |
| `flicker` | Projector exposure flicker. |
| `gate_weave` | Slight film-gate jitter. |
| `fog` | Depth fog: far things fade into haze. |
| `haze_warm` | Warm sunlit haze by depth. |
| `dust_motes` | Floating dust motes in the light, at their true depth. |
| `snow` | Falling snow with depth. |
| `rain` | Rain streaks with depth. |
| `embers` | Rising embers. |
| `petals` | Drifting petals. |
| `bokeh` | Out-of-focus light orbs. |
| `sparkles` | Twinkling sparkles. |
| `fireflies` | Glowing fireflies. |
| `light_sweep` | A light sweep gliding across the frame. |
| `glitch` | Digital glitches. |
| `vhs` | VHS tape look. |
| `lidar` | A depth scan sweeping through the scene. |
| `flash_in` | A white flash at the start. |
| `flash_pops` | Camera flashes popping. |
| `speed_lines` | Zoom-blur speed streaks. |
| `god_rays` | Light rays from the brightest area. |
| `scanlines` | CRT scanlines. |
| `shake_blur` | Directional blur on shaky frames. |

Order of work on every frame: scene effects that know depth (fog, particles, light sweep, depth scan), then the lens (bloom, halation, chromatic aberration), then the grade, then the film stock (weave, flicker, dust, grain, tape), then the frame (flashes, letterbox). Particles are placed in 3D in front of the camera and hidden behind nearer parts of the scene, so snow falls behind a person and in front of the hills.
