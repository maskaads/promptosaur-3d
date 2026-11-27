<p align="center">
  <img src="assets/hero.svg" alt="The same 20-second CGI shot five ways: low effort $7, high $25, max $134, Ultracode $1,440, draft plus video model $23" width="100%">
</p>

# cgi-shot

A skill for AI agents that build cinematic CGI shots in **Unreal Engine 5** or **Blender**: one instruction file the agent reads before it starts, seven reference notes with the numbers a 3D studio works by, and six small tools that check the scene and the frames.

It comes from the Promptosaur test **"I Gave Claude Fable 5.2 $1,440 to Create 20 Seconds of CGI"**: the same shot (a sailing ship in a storm at night, a lighthouse on a cliff, one camera move, 20 seconds) on low, high and max effort, then with Ultracode, real engines and an asset library, then as a cheap draft handed to a video model. The method inside is a cut-down, translated version of the production pipeline we use for our own 3D explainers.

## Quick start

1. Copy [`cgi-shot.md`](cgi-shot.md), the [`reference/`](reference) folder and, if you want the checks, the [`tools/`](tools) folder into your project.
2. Start your prompt with:

   ```
   Read cgi-shot.md first and follow it.
   ```

3. Every time something breaks and one sentence fixes it, add that sentence to section 10.

**Claude Code as a skill:**

```
git clone https://github.com/maskaads/promptosaur-3d
cp -r promptosaur-3d/skills/cgi-shot ~/.claude/skills/
cp -r promptosaur-3d/tools ~/.claude/skills/cgi-shot/
pip install -r ~/.claude/skills/cgi-shot/tools/requirements.txt
```

## What the test showed

| Run | Cost (API prices) | Time | What it bought |
|---|---|---|---|
| Low effort, everything in code | about $7 | 20 min | a good wave dip at 2 s; rain as one sheet, a near-black hull, 1-pixel ropes, no shadows |
| High effort, everything in code | about $25 | 1 h | a readable ship: lit windows, lanterns, rigging, lightning and thunder in sync; flat window grid, sails like boards |
| Max effort, everything in code | about $134 | 2 h 10 min | more detail (a name on the stern, crew, furled sails) and eight self-made frame checkers; still a ship made of code |
| Ultracode: 55 agents, Unreal + Blender, bought assets, a written procedure | about $1,440 | 13 h | a real ship and a real sea; the team wrote its own checker for random bad ocean frames |
| Low draft stripped to flat colours + one video-model generation | about $23 | under 1 h | the version that looks filmed, but it is a video file: a new angle means a new generation |

More thinking time pays off up to high. After that the limit is the material: a ship built from formulas stays a ship made of code. That is why this file starts with the route and the asset library.

## What is inside the file

| Section | What it does |
|---|---|
| 0. Pick the route | one filmed-looking shot: draft + video model; a place you will film again: engine + asset library |
| 1. Order of work | plan, library first, gray blockout with the final camera, assets fixed in Blender, environment and light, effects, a test render and notes between every step, image-sequence render, review |
| 2. Blockout | real sizes, the final camera move, frame numbers burned in |
| 3. Asset library | one record per asset, licenses that allow publishing, whole systems moved as one unit |
| 4. Placement | every prop has a reason, placed by code, contact within 1 cm, penetration under 1 mm |
| 5. Light | motivated lights, fill 2.3 to 3 stops under the key, hero clipping at most 0.5% |
| 6. Camera | speeds in hero lengths per second, pan limits per lens, no collisions, shake only from events |
| 7. Render and review | stills plus 2 s of motion before any full render, 250-frame chunks, glitch check, four fresh reviewers |
| 8. Draft + video model | the flat-colour guide and a prompt that turns colours into labels |
| 9. Self-check | eight questions before "done" |
| 10. Fix sentences | 13 sentences, each from a broken result |

The [`reference/`](reference) notes go deeper: about 70 Unreal traps with the exact setting that fixes each (Movie Render Queue warm-up, texture streaming, reference motion blur, Ultra Dynamic Sky in MRQ, Path Tracer and Nanite, render resume), sampling numbers, light ratios, lens and speed tables, placement and contact tolerances, license rules and review checklists.

## The tools

Python 3.9+, numpy and pillow; `blender_check.py` runs inside Blender 4 or 5.

| Tool | What it does | Tested on |
|---|---|---|
| [`blender_check.py`](tools/blender_check.py) | floating and sunk objects (ray from the lowest point, props may stand on props), surfaces that cut through each other (real triangles, so touching faces and parts of one asset are fine), unit mistakes, height against the catalog, unapplied scale, empty material slots | a test scene with 8 planted defects: all 8 found, nothing else. A real 57-part character scene: 2.4 s |
| [`frame_glitch.py`](tools/frame_glitch.py) | single bad frames in a render: each frame against the average of its neighbours, per tile, against the usual level of that tile; cuts are ignored. Prints a re-render list | fast synthetic water with a wrong wave set in the lower third, a one-frame flash and a popping object: all 3 found, no false hits, no hits on a clean sequence. On a real 10 s opener it found a jaw that half closes for one frame (below) |
| [`library_check.py`](tools/library_check.py) | checks `library.json` (template in [`templates/`](templates)): missing files, missing fields, duplicate ids, risky licenses, model files with no record; writes `LIBRARY.md` for the agent | a catalog with planted errors |
| [`review.py`](tools/review.py) | contact sheets per shot, empty / dark / burned / frozen frames, final file check with loudness and true peak | from [promptosaur-motion](https://github.com/maskaads/promptosaur-motion) |
| [`watchdog.py`](tools/watchdog.py) | restarts a render that stopped writing frames | from promptosaur-motion |

<p align="center"><img src="assets/glitch-example.png" alt="Frames 159 to 161 of a rendered opener: on frame 160 the dinosaur's jaw half closes for one frame" width="840"></p>

```
python tools/frame_glitch.py frames/
BAD  frame 160    5.6 levels off the average of its neighbours, 9.9x the usual for that spot
re-render: 160
```

## Templates and prompts

- [`templates/plan.md`](templates/plan.md): the plan the agent writes before building.
- [`templates/library.json`](templates/library.json): two example catalog records.
- [`templates/video-model-prompt.txt`](templates/video-model-prompt.txt): the colour-key prompt for the draft + video model route.
- [`prompts/storm-shot-example.txt`](prompts/storm-shot-example.txt): an example brief in the two-paragraph form from the video (scene, then camera). It is an example, not the exact prompt from the test.

## Related

[promptosaur-motion](https://github.com/maskaads/promptosaur-motion): the skill from the previous video, for motion graphics, explainers and 3D in the browser.

## License

MIT. Check the licenses of the assets you put next to it; they are not covered by this one.
