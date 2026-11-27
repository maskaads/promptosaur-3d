# Camera

Part of cgi-shot.md. Distilled from a production method for photoreal 3D shots; engine notes refer to Unreal Engine 5.6 to 5.8. "(unverified)" marks items the method itself had not confirmed; test them on your build.

- Before the first key answer six questions: what the viewer learns (one sentence); point of interest in the first and last frame; motive of the move; lens, distance, aperture; shot length and events every 2-3 s; how it joins its neighbours.
- One motive per move: follow the hero, reveal, connect cause to effect, emphasise, describe the place, pass through, or keep alive with a drift of 1-3% of distance per second. Two main motives = split the shot.
- One continuous crane-like trajectory per shot, moving from the first frame; 2-4 control points (5-6 only for a long fly-through). Orbit from 4+ points on the arc (Catmull-Rom with 2-3 points cuts the arc into a chord). Look target lags a moving hero by 2-4 frames.
- Shots start and end mid-motion: keys, acceleration and braking sit outside the frame range. A start from rest inside the shot only when the start is the event.
- Reject: velocity direction change > 75° within 3 frames; a stop mid-shot; adjacent key-interval speeds differing more than 2×; "back, sideways, sideways".
- Speed in hero distances per second: drift 0.01-0.03, calm 0.05-0.10, working 0.10-0.20, accent/following a fast hero 0.25-0.50, transition > 0.5 only for ≤ 1 s. While a caption is read: ≤ 0.03 dist/s, rotation ≤ 3°/s.
- Pan from a fixed point no faster than HFOV/7 °/s: 18 mm 12.9, 24 mm 10.5, 35 mm 7.8, 50 mm 5.7, 85 mm 3.4, 100 mm 2.9. Orbit around a centred hero may use up to 2× that; calm orbit 6-15°/s; no full 360° turntable; orbit rise 5-15°.
- Zoom 1-4%/s inside a slow push; a focal change > ×1.3 in a shot reads as a zoom. Shake only as a physical event: 0.1-0.3% of frame, decay 1-2 s, as noise on top of keys.
- Ease: cut-in-motion side ease 0; scene start ease_in 0.10-0.15; end of thought ease_out 0.20-0.35. Same ease on both ends of every shot = slideshow. Never three push-ins in a row.
- Distance: working shot holds the hero at 30-50% of frame width (2.2-3.7 hero sizes at 40 mm, 3.6-6 at 65 mm). Wide shots only as 3-5 s entries/exits. Too close is also a fail: structure and one neighbouring part must stay visible. Frame width W = 36 / mm × d. Pixel size on the object p = d · 36 / (f · 1920).
- Framing sizes: wide 10-25% (3-5 s), full 50-80% (2-4 s), medium 30-50%, close 50-80% of one part (2-3 s), detail > 80% (1-2 s, 3 s with text).
- Lenses (36 mm filmback, CoC 0.03 mm, default 40 mm): 18-24 inside tight spaces; 28-35 place overview; 40-50 main explanatory lens; 65-100 detail and macro; 135-200 compression, rarely. Scene family 2-3 focal lengths ~×1.4 apart (28 → 40 → 55 → 85); 40 → 45 across a cut looks like a mistake. Perspective = distance, framing at the same perspective = focal length. Push-ins on 40-50 mm (invisible at 85 mm).
- Focus: tracking focus on the hero; whole hero sharp, only background soft (too shallow DOF looks fake). Needed DOF = hero depth along the camera axis × 1.3. Exact f-stops: 40 mm at 15 cm for 2 cm → f/32; 40 mm at 15 cm for 4 cm → f/64; 65 mm at 25 cm for 4 cm → f/61; 50 mm at 25 cm for 1.3 cm → f/11. Focus pulls 0.5-1 s, only on a narration cue. Text lies in the focal plane, ≤ 30° to camera.
- Depth: at least three depth cues per frame (overlap, parallax, haze, tonal and colour separation, perspective, texture diminishing); a foreground at 1/3 of the hero distance gives visible parallax.
- Collision: camera never passes through objects or effect streams. For every frame the camera is outside the bounds of all actors within 2 hero distances, with margin ≥ near clip plane + 1 cm. Path clearance ≥ 6 cm on macro, 30 cm on wide shots. Check a top view of camera, hero, streams and labels.
- Events every 2-3 s in long shots (part lights up, callout, layer opens, focus pull, light moves); camera never stops between events. Shot length = max(phrase + pause, reading time = characters / 14 + 0.5 s with 1.5 s minimum, understanding time).
- Cuts: same subject needs ≥ 30° angle change or ≥ ×1.5 image scale (along the axis ×2); framing steps 1-2 sizes; point of interest moves ≤ 0.10 frame width (0.15 tolerable); motion-to-motion direction cosine > 0.5 (better 0.8), speed within ×1.5.
- Scale journeys: distance changes exponentially d(t) = d0 · (d1/d0)^(t/T); 1.5-3 s per order of magnitude, 2-4 s stops.
- Safe zone for labels: 150 px at the sides, 90 px top and bottom (1080p).
