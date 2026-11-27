# Review

Part of cgi-shot.md. Distilled from a production method for photoreal 3D shots; engine notes refer to Unreal Engine 5.6 to 5.8. "(unverified)" marks items the method itself had not confirmed; test them on your build.

- Severity: blocker (cannot ship: instant-reject item, visible penetration above threshold, wrong or unsourced number on screen, eyeballed scale, black/broken/checkerboard frame, unreadable text, mechanism named but its work not shown, forbidden asset); major (viewer notices at 1×: texture repeat, speckled gloss, focus off hero, camera jerk, background flicker, shadow noise at 1×, light from nowhere, caption over the hero); minor (only at 100% on a still). Three minors of one kind = one major.
- Verdict only "ship" (minors listed) or "return: step N, reason". N is the step where the defect was born (shape → model, meaning → idea, overexposure → light). Re-check that step and every later step the fix touched; keep the accepted parts.
- Mandatory snapshots per gate: orthographic top (intersections, layout, camera path, free passage); eye level 1.6 m (place reads real); shot camera at start, middle, end; hero 3/4 close-up; render beside the reference photo at the same angle and frame share. Judge light and materials only on final-renderer stills with final settings.
- Motion review: contact strip every 0.25 s (6×4 tiles); cut sheet with the last 6 frames of A and first 6 of B; render-chunk joins; the mp4 at 1× three times in a row looking for jerks, shake, popping elements, background flicker, doubled fast parts, fireflies.
- Independent critic: a fresh-context reviewer gets only images, reference photos and checklists, never the author's notes. It first writes in one sentence what it understood without sound, then reads the intended idea and says whether it matches, then guesses render vs photo on texture crops (better than 50/50 → back to materials), then runs the checklist. The author fixes only after the verdict.
- Numbers (each written down, an item without a number or file does not count):
  - silhouette IoU with photo ≥ 0.96; 5 key dimensions within 2%;
  - fastener/part count ≥ count on the photo; each visible part > 1% of frame carries ≥ 3 real features (chamfer, hole, thread, label, seam, draft, flange, slot);
  - texture crop 256×256 vs macro photo at similar px/mm (within ×1.5): σ and 4-32 px band energy within 0.6-1.6 of the photo (below = plastic/mush, above = noise);
  - texture density ≥ screen density at the closest shot (normals ×1.5, unverified); anti-tiling preview 3×3 tiles with no repeat found in 5 s;
  - emptiness grid 4×4 on stills: a cell is empty with no actor nearer than the far wall and luminance σ < 0.02; ≤ 2 of 16 empty; ≥ 3 separated depth groups;
  - fill −2.3…−3 stops, background −1…−2 stops, hero clipping ≤ 0.5%;
  - caption cap height ≥ 20 px, text contrast ≥ 4.5:1;
  - final camera never closer than 0.9 × the planned closest distance, pixel size ≥ 0.9 × planned, otherwise model and materials are re-approved for the new distance;
  - fps and frame count by ffprobe equal the project fps and duration × fps.
- PBR sanity: dielectric base 0.013-0.8 linear (sRGB 30-231), metal 0.5-1.0, Metallic 0 or 1 (in between only on masked transitions), Specular 0.5; rust/patina Metallic 0; roughness with variation, never one flat value on a hero; dark ≠ glossy (black rubber 0.85, black glass 0.03). Lookdev first under a neutral rig (18% grey background, grey and chrome balls), a material that only works under one light is fitted to that light.
- Instant reject list (generic): primitive instead of a part; grey mannequin; black void, grid void or HDRI backdrop; default material, flat colour, visible texture repeat; single light, front light, speckled gloss everywhere; floating or intersecting objects, eyeballed scale; place without a story; paper like cardboard or with a shadow gap; motion the real mechanism cannot do; distant camera on a small object, aimless 360° orbit, three push-ins in a row; so close nothing around is visible; text floating without an anchor or unreadable; an element blinking in-out-in; a mechanism named but its work not shown.
- Honesty: report only what was really done (files opened, frames viewed, times the video played at 1×, numbers measured). "Checked" is not allowed if only the strip was viewed. Unchecked items are named with the reason. Readability approval is not artistic approval; rate composition, materials and set dressing on a separate line.

## Four reviewers

Each reviewer is a fresh sub-agent. It gets only the frames, the contact sheets (`review.py sheet`), the mp4 and its own checklist, never the author's notes. Verdict: "ship" (minor notes listed) or "return to step N, reason".

**Story.** First, in one sentence, what it understood from the picture alone, without sound. Then it reads the intended idea from `plan.md` and says whether they match. Does every event (the lightning, the lamp turning on) land on its second and read at 1x? Does the shot end on a clear final image?

**Camera.** One motive, one continuous move, no stop mid-shot, no direction change above 75 degrees within 3 frames, speeds inside the limits of `camera.md`, the camera outside every object and effect in every frame, focus on the hero, three depth cues in every frame.

**Picture.** Every light motivated; fill 2.3 to 3 stops under the key; hero clipping at most 0.5%; no default material, no visible texture repeat, no floating or intersecting objects, no single-frame glitch (`frame_glitch.py` report), no checkerboard or black frames, no fireflies at 1x. It also guesses render or photo on 5 texture crops; better than 50/50 sends materials back.

**Sound.** Every visible event has its sound and lands on its frame (thunder a moment after the flash, by distance: 1 s per 340 m); a bed under everything; no clipping; loudness near -14 LUFS with true peak at -1 dBFS or lower (`review.py final`).
