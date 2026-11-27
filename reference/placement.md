# Physics, placement and contact

Part of cgi-shot.md. Distilled from a production method for photoreal 3D shots; engine notes refer to Unreal Engine 5.6 to 5.8. "(unverified)" marks items the method itself had not confirmed; test them on your build.

- Write the kinematic model before the first key: fixed base, driver, driven links, joint type/axis/limits/max speed, ratios with source, rigid lengths, what touches what. Drive each mechanism from one parameter.
- Analytic keys for gears, screws, racks, cranks, cables, belts, levers; simulation only where it explains a force (falls, impacts, grasps, cables, loose parts, cloth); Chaos for fracture (CCD on fast small bodies).
- Tolerances: ratios ±0.1%, link length ±0.1 mm, no limit violations; free fall g = 9.81 ± 2% (fit z(t) = z0 + v0·t − g·t²/2). No hand-keyed falls: 0.8 m table drop lasts 0.40 s.
- Gear strobing: rotation per frame must stay under half a tooth pitch, ω < fps · 180°/z (z = 24 → 180°/s at 24 fps); faster = label slow motion or rely on motion blur checked in motion. Constant rotation keyed linearly, no ease.
- Penetration of visual meshes (not collision shapes) ≤ min(1 mm, 2·p) in every frame, p = pixel size on the object (14 cm at 65 mm → p = 0.04 mm → threshold 0.08 mm). Resting contacts: gap ≤ max(0.3 mm, 2·p), nothing floats. Paper/cloth lying on a surface: gap ≤ 0.3 mm.
- Checker method: moving pairs every frame, mutually static pairs every 10th frame, test mesh chord ≤ half the threshold, bounding-box pre-filter with 5 mm margin, signed distance from surface samples ≥ 4 per mm² in both directions; non-closed meshes reported by name.
- A check that has never failed proves nothing: give each mechanism a deliberate break (planet gear off by half a tooth gave 108 mm³, piston +0.2 mm gave 2356 mm³) and confirm it is caught.
- Bake at delivery fps. Never resample a baked contact simulation (25 → 24 pushed feet through the floor); resample source data at joint level, then re-simulate. Rotations between frames by quaternion slerp; never duplicate or drop frames.
- Fluids: obstacle walls thinner than 5 cells leak (12 mm wall at 6.25 mm cells let water 10.3 mm in); clamp vertices inside bodies to the surface. Pours and splashes need a fluid sim; a bottle "pouring" with no stream is unfinished.
- Placement by code, never by eye: site analysis (slope over 20 m ≤ 4° to build, ≤ 12° for roads; RMS roughness over 30 m ≤ 0.8 m; ≥ 200 m from slopes steeper than 20°), then a site plan, then a prop list where every item has why/who uses it/what it stands on.
- Layout file per item: asset, position, yaw, scale, why, support (ground, pad or another item), max slope; plus distance rules between items. Measure each asset's real bottom, set height from the highest terrain point under the base, place, then verify the gap between object bottom and ground ≤ 1 cm. Too steep → add a pad or supports; never tilt or float.
- Height is measured from the lowest element (a ship's keel): tall stands need an explicit offset or the object floats.
- Ground under vehicles is real terrain with relief, material layers and scatter; a flat plane with one texture shows repetition. Tracks sit on hard ground at ground level, no puddles under them.
- Rocks in clusters and screes, ground-coloured, half buried; uniform light gravel looks crude. Terrain detail finer than 1 m goes into normal maps and scatter (noise finer than 2 m on a 0.5 m grid becomes blobs). Build a close terrain as one mesh with normals computed over the whole grid; tiled pieces show dark seam lines.
- Puddles: water plane at puddle level extended 1.5 m beyond its edge, so the shore is the intersection with the ground.
- Physics numbers passing does not make a good shot: report three stages (numbers match, compared to the real thing, accepted by a reviewer).
