# Light

Part of cgi-shot.md. Distilled from a production method for photoreal 3D shots; engine notes refer to Unreal Engine 5.6 to 5.8. "(unverified)" marks items the method itself had not confirmed; test them on your build.

- Roles: key (form, main shadow), fill (opens shadow), rim (separates silhouette, draws metal edges), background (keeps depth from falling to black), practicals (lamps, screens, LEDs in frame). Sources large and soft; a single hard source does not exist in real life except the sun in space.
- A stop = doubling. Fill 5-8× weaker than key on the hero: −2.3…−3 stops. Textbook 2:1 (1 stop) gives a flat image without form, a typical CG tell.
- Rim on the edge: 0.5-1 of key. Background 1-2 stops below the lit side of the hero. No large zones below −6 stops unless the darkness is a written decision.
- Light intensity numbers do not give the ratio: E = I / d² (rect: valid when d > 5 source sizes). Example: key 45 cd at 0.73 m ≈ 84 lx, fill 7 cd at 1.58 m ≈ 2.8 lx: 6.4× in cd, about 30× (4.9 stops) on the hero. Always measure on the render.
- Measure: luminance Y = 0.2126 R + 0.7152 G + 0.0722 B on linear stills, hero mask, median per zone, stops = log2(Y / Y_key), false colour one step per stop.
- Order: everything off but key; key from its motive until form reads from the shot camera → add rim until the edge separates on all three stills → add fill, tune to −2.3…−3 stops → background → practicals (emissive + real light) → chrome ball at the hero position to see reflections → measure and record. Change one variable per pass, keep a still for each.
- Motivation: every light is visible in frame or logical (off-screen lamp, window, screen); shadows agree with visible lamps. Practical = visible emissive plus a real low-power light next to it; emissive alone lights weakly and noisily.
- Hero sits in the brightest zone (or next to it) on all three stills. Clipping on the hero ≤ 0.5% of pixels, except highlights and practicals.
- Fix overexposure with light, never with exposure. Exposure manual (`AEM_MANUAL`, `auto_exposure_bias`), same EV for all shots of a place.
- Interior: Sky Light above 0.3 kills shadows; walls no darker than 0.25 albedo (0.05 plaster kept the room black under any light).
- No front light on a grey background; product setup = large soft source above-behind, low grazing light from the side, cool rim.
- Reflections: camera never on the mirror direction of a lamp; large ceiling panels flood lacquer and glossy tables (drop the ceiling light or raise lacquer roughness to ≥ 0.45). For metal use 2-3 strips and one large source, no point lights: a softbox gives a smooth gradient, a strip a crisp edge line.
- Grazing light at 15-25° to a surface shows paper texture, folds and embossing.
- Colour temperature (approx.): candle 1800 K, household tungsten 2700 K, studio tungsten 3200 K, office LED 4000-5000 K, daylight 5500 K, overcast 6500 K, moonlight/blue hour 8000+ K. Warm inside / cool outside is the familiar contrast; keep white balance from shifting the whole image.
- Space: one directional sun, source angle 0.53°, ~128,000 lx at Earth orbit; no sky light, no haze; earthshine blue, kept 5-8× weaker than the sun. Stars vanish at that exposure; if the shot needs them, add them as a separate deliberate layer.
- Light moves only with a reason (strip gliding over a part, lamp switched on by a narration word, screen state change, time-lapse sun). Flicker on 1-2 sources at most.
- Haze: never fill the whole shot with fog; light beams read from a narrow spot (cone 7-11°). A place spec copied from another inherits its fog: set fog explicitly every time.
