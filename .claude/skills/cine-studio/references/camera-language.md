# Camera language: what each move does to a viewer

Use this to choose a move for what the shot must make the viewer feel, then pick the preset.
Claims carry their source; where the evidence is film craft rather than a study, it says so.

## Moves and their effect

**Moving in (dolly in, push in, Steadicam approach).** Bringing the camera toward a subject selects
what the viewer attends to and intensifies the emotion on it. Philosophy of film describes the
close-up as the moviemaker's way of directing attention exactly where and when it is wanted, and of
stirring pity for a character ([10.1111/j.1475-4975.2010.00197.x](https://doi.org/10.1111/j.1475-4975.2010.00197.x)). In an
experiment with web video, a close-up version made viewers rate the character's emotion as more
negative (more intense) than a medium shot of the same scene (Verleur et al., *BJET*, 2011,
[10.1111/j.1467-8535.2010.01065.x](https://doi.org/10.1111/j.1467-8535.2010.01065.x)).
Presets: `dolly_in`, `dolly_in_fast`, `double_dolly`, `face_punch`, `shallow_push`.

**The kind of approach matters.** In an EEG study of approaching camera moves, a Steadicam approach
produced the strongest motor-system response in viewers, more than a dolly or a zoom, because it
best simulates a person walking up (Heimann et al. 2014, summarised by Balzarotti et al.,
*Cognitive Science*, 2021, [10.1111/cogs.12969](https://doi.org/10.1111/cogs.12969)); a later study
in *Autism Research* replicated it in neurotypical adults, with Steadicam above still and zoom
([10.1002/aur.70012](https://doi.org/10.1002/aur.70012)). A zoom only magnifies; a dolly or
Steadicam move changes perspective, which is why near and far separate. Use `steadicam_push` for an
embodied approach and `zoom_in` only when a flat, observational magnification is wanted.

**Moving out and widening (dolly out, crane up, aerial pull-back).** Widening the field can build
suspense by revealing what the character cannot see, such as the waterfall ahead (the same
philosophy-of-film paper, above). A long shot is the baseline that shows where people are; a full shot adds the space and
situation; medium and close shots focus on the person (*Concurrency and Computation*,
[10.1002/cpe.6257](https://doi.org/10.1002/cpe.6257)). Presets: `dolly_out`, `crane_up`,
`aerial_pullback`, `pull_through`, `drone_rise`.

**Dolly zoom (vertigo).** The camera moves one way while the lens zooms the other, so the subject
keeps its size while the background grows or shrinks. "Seeing a shift in perspective without a size
change is highly unsettling for human perception"; Hitchcock's track-out in *Vertigo* makes the
audience share the hero's fear of heights (an anthropological study of fear and film,
[10.1111/1469-8676.12033](https://doi.org/10.1111/1469-8676.12033)). The same source notes that a
track-in zoom "throws" the viewer toward the object of fear. Use for shock, realisation, dread.
Presets: `dolly_zoom_in`, `dolly_zoom_out`, `vertigo_spiral`.

**Camera height (low angle, high angle).** Characters shot from low angles are rated as more
dominant than from high angles (Mandell and Shaw 1973 and Kraft 1987, as reviewed and tested by
Verleur et al. 2011, above, where low-angle close-ups made the second character significantly more dominant).
For objects, an upward-looking camera raised product evaluations, mainly when viewers were not
paying close attention (Meyers-Levy and Peracchio 1992, abstracted in *JPIM*,
[10.1111/1540-5885.540311-i28](https://doi.org/10.1111/1540-5885.540311-i28)), and verticality cues
raise perceived luxury (van Rompay et al., *Psychology & Marketing*, 2012,
[10.1002/mar.20574](https://doi.org/10.1002/mar.20574)). Presets that end low and looking up:
`hero_rise`, `crane_down`. A high angle (`crane_over`, `tilt_down` from above) makes a subject
smaller and more vulnerable.

**Handheld, body cam, POV.** Subjective camera shots turn the viewer from spectator into
participant; rapid point-of-view movement gave viewers a sense of physical movement, excitement and
involvement, and more arousal on a larger screen (Lombard and Ditton, *JCMC*, 1997,
[10.1111/j.1083-6101.1997.tb00072.x](https://doi.org/10.1111/j.1083-6101.1997.tb00072.x); Lombard et
al., *Human Communication Research*, 2000,
[10.1111/j.1468-2958.2000.tb00750.x](https://doi.org/10.1111/j.1468-2958.2000.tb00750.x)). The same
review warns that continuous rapid POV motion causes queasiness, and it is used to study motion
sickness: keep shake short and moderate. A shaky handheld camera is also the language of
observational documentary realism (Ezerova, *The Russian Review*, 2026,
[10.1111/russ.70159](https://doi.org/10.1111/russ.70159)). Presets: `handheld`, `shaky`,
`body_cam`, `follow`, `fpv_dive`, `fpv_flyby`.

**Steadicam glide.** Gliding Steadicam movement gives "a sense of suspended slowness", a floating,
dreamlike quality (*Visual Anthropology Review*,
[10.1111/var.12245](https://doi.org/10.1111/var.12245)). Presets: `steadicam_push`, `drift`,
`breathe`.

**Lateral moves (truck, arc, orbit).** A moving camera adds depth cues: near things move faster
across the frame than far things (motion parallax), which strengthens presence (Lombard and Ditton
1997, above). This is the main reason a 2.5D move looks three-dimensional. Presets: `truck_left`,
`truck_right`, `drift`, `arc_left`, `arc_right`, `orbit_swing`, `turntable`.

**Fast moves (crash zoom, whip pan, snap zoom).** Film craft rather than a study: fast moves mark a
beat (a reaction, a joke, a cut point) and are read as energy. They need motion blur or they strobe
(see below). Presets: `crash_zoom_in`, `snap_zoom`, `whip_pan_left`, `whip_pan_right`, `impact`.

## Shot sizes

| Size | Shows | Use |
|---|---|---|
| Long / wide | Where everyone is, the place | Establishing, endings, scale |
| Full | A whole person and the space round them | Action, situation |
| Medium | Waist up | Conversation, the person in context |
| Close-up | The face | Emotion, intensity |
| Extreme close-up | Eyes, mouth, a detail | Shock, intimacy, a clue |

The sizes, from the long shot as the baseline to the close-up as the detail, follow the
*Concurrency and Computation* paper above. Moving between sizes within one shot (push in, pull out)
carries the same meanings over time.

## Motion, blur and frame rate

- Motion portrayal is a balance of motion blur, strobing (judder) and flicker, set by the shutter
  time ("time aperture") and the frame rate (*SMPTE Motion Imaging Journal*, 2012,
  [10.1002/j.2637-496X.2012.tb00565.x](https://doi.org/10.1002/j.2637-496X.2012.tb00565.x)).
- A 180-degree shutter (open for half of each frame) gives motion blur suited to normal playback;
  synthetic motion blur is made to match it (Brostow and Essa, as reviewed in *Computer Graphics
  Forum*, [10.1111/cgf.13646](https://doi.org/10.1111/cgf.13646)). cine-studio's default shutter is 0.5
  (180 degrees); fast presets use 0.6-0.8; `long_exposure` uses a very long one.
- Viewers find flicker more noticeable than slight over-blurring (*Computer Graphics Forum*,
  [10.1111/cgf.13033](https://doi.org/10.1111/cgf.13033)): when in doubt, blur a little more.
- Higher frame rates reduce blur and jerkiness: 120 fps was clearly better than 60 fps in a
  psychophysical test (Society for Information Display,
  [10.1889/1.2451560](https://doi.org/10.1889/1.2451560)). Use `--fps 60` for very fast moves; 24 for
  a film feel with slow moves.
- Photosensitive safety: no more than three flashes in any one second (WCAG 2.3.1).

## Directing a sequence

- Camera-control systems for film use "a limited set of precise manoeuvres" (framing, tracking,
  panning, zooming) rather than free movement (*Journal of Visualization and Computer Animation*,
  1996, [10.1002/(SICI)1099-1778(199604)7:2<61::AID-VIS142>3.0.CO;2-3](https://doi.org/10.1002/(SICI)1099-1778(199604)7:2%3C61::AID-VIS142%3E3.0.CO;2-3));
  forty years of virtual-cinematographer research encode film idioms as rules over such shots
  (a survey in *Computer Graphics Forum*, [10.1111/cgf.142663](https://doi.org/10.1111/cgf.142663)).
  cine-studio follows this: one named move per shot.
- Order for a short reel: open wide or calm (`breathe`, `aerial_pullback`, `drift`), build with
  approaches and arcs, punctuate with one fast move, close on a widening or still shot.
- Shot length is film craft: 3-4 s shots for energy, 5-7 s for calm. Movement in the picture also
  changes how long a shot feels, since motion in what is seen can distort viewers' judgements of time
  (Balzarotti et al. 2021, above).
- Keep screen direction: after an `arc_right`, a `truck_right` continues the motion; reversing
  direction at a cut reads as a jolt.

## Which subject suits which move

| Photo | Strong moves | Avoid |
|---|---|---|
| Portrait, clear face | `face_punch`, `eyes_in`, `shallow_push`, `rack_focus_back` | Big orbits (the cut-out's edge shows) |
| Person in a landscape | `dolly_in`, `crane_up`, `arc_right`, `dolly_zoom_out` | Fly-ins that end with the person filling the frame |
| Landscape, no subject | `drift`, `drone_rise`, `aerial_pullback`, `hyperlapse` | Face moves |
| Something in front of the subject | `push_through`, `rack_focus_front` | - |
| Product on a plain background | `turntable`, `slide_lock`, `shallow_push` | Shake |
| Group photo | `breathe`, `dolly_in` at 0.6 intensity, `drift` | Fast moves, big arcs |
| Old or flat photo | `breathe`, `zoom_in`, looks and film effects | Large lateral moves |
