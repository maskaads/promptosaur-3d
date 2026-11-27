# Asset library

Part of cgi-shot.md. Distilled from a production method for photoreal 3D shots; engine notes refer to Unreal Engine 5.6 to 5.8. "(unverified)" marks items the method itself had not confirmed; test them on your build.

- Read documentation before using anything: library notes, the pack's card, the author's docs, the manual inside the asset, and always the author's demo level (open it and read the actor values). Then the docs for the specific element. Only then build.
- If a tool misbehaves, find the cause yourself (log, docs, isolate one factor at a time); record cause and fix, never just "doesn't work"; no fix → propose an alternative.
- Catalog packs by category with English keywords (`barrel`, `crate`, `cable`, `debris`, `rock`); search returns pack id and asset path.
- Copy an asset with all dependencies, keeping its original paths; refuse partial dependency sets; move whole systems (fog, water, sky) as a unit. Do not mix versions of one pack. After copying: rescan asset paths, check material statistics, render a test frame.
- Before searching, write the list of what really lies in such a place by layers: ground and its marks, natural debris, human traces, machinery, air (dust, smoke). Put each item where it belongs (cable runs machine → panel, barrels by the cabin); random scatter reads as generator junk.
- Scale: work in real-size metres; measure a known edge after import; keep a scale reference in every place (door, person, mug, A4 sheet). Take items from a glTF set one by one instead of scaling the whole set; do not scale kits made at another scale (cave arches scaled 4× looked terrible).
- Per-asset record: id, kind (model, texture, material, hdri, cad, robot, scan, font, motion), name, file, source, url, author, license (SPDX code where it exists), license_url, attribution_required, attribution text, access needed, download date, sha256, scale check (unit, what it was checked against), close-up check (distance, result), what you modified, verdict allowed/forbidden, used_by (which shots took it). No record = not in the shot.
- License rules for a monetised channel: no NC (non-commercial), no ND (you will change materials, scale, cut it), no source whose terms you have not read. Verify the licence page before first use of a new source and store the link.
- CC-BY credit line: "<title>" (<author>), <url>, licence CC BY 4.0. Modified: materials, scale, cut. Author field is never empty for CC-BY; write "no author listed on page" if so.
- Build once, reuse: accepted models, materials, instruments and places go to the shared library with their record; check the library before building. A frozen place is data (room, lamps, light rig, view out of the window); a change makes a new version and new approval stills.
- Get every reference at the highest resolution before building a replica (one 1080p frame led to a wrong leg structure while a 1440p video was public).
