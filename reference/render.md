# Render

Part of cgi-shot.md. Distilled from a production method for photoreal 3D shots; engine notes refer to Unreal Engine 5.6 to 5.8. "(unverified)" marks items the method itself had not confirmed; test them on your build.

- Render only translates approved model, light and camera into pixels. If a test frame shows a model/light/camera error, go back to that step; more samples only remove noise.
- Total samples = spatial × temporal; MRQ ignores spp in the Post Process Volume.
- Measured trade-off (720p, Path Tracer, error vs 256 spp reference / background flicker):

| spatial × temporal | spp | error | flicker | verdict |
|---|---|---|---|---|
| 8×4, per-sub-frame denoise | 32 | 1.167 | 0.721 | duplicate limbs, reject |
| 8×4, reference motion blur | 32 | 0.904 | 0.951 | flickers most, never use |
| 4×16, reference motion blur | 64 | 0.746 | 0.817 | standard |
| 8×16, reference motion blur | 128 | 0.616 | 0.697 | hero shots |
| 16×16 | 256 | 0.520 | 0.601 | reference only |

- Hero (128 spp): glass, lenses, macro closer than 30 cm, dark interiors, fine markings, slow camera on the hero (noise stays visible longest). Static camera and scene: 64×1. Motion test: 8 spp, never for approval.
- 1080p costs about 2.3× 720p. Measure seconds per frame on your real scene before budgeting.
- Exposure manual, in camera post-process. Filmback 36 × 20.25 mm so focal lengths match real lenses. Shutter 180° = 1/(2·fps) s, Motion Blur Amount 0.5.
- Test before full render, always with final settings: three stills (start, middle, end) checked at 100% for shadow noise, focus, checkerboard, text; plus a 20-frame strip at the fastest moment. Play the strip at 1× and difference adjacent frames ×8 on the background: no blotches changing frame to frame. The first strip frame must not differ from the second (missing text or effect = warm-up too short). Log peak VRAM.
- Look at 2 s of continuous motion before any full render: 32 spp looked fine as a still and flickered in motion.
- Output: PNG sequence `<shot>.{frame_number}`, 4 digits, 1920×1080. Alpha only when the edit needs a layer.
- Chunks: one shot = one job, cut into 250-frame chunks, each in a fresh process; a crash loses one chunk.
- Watchdog: every 60 s check the newest frame's time; 12 min without a new frame (counting from launch) → kill the editor and crash reporter, restart from the first missing frame; 3 restarts on the same frame → mark failed, move on; every 5 min log frames done, s/frame, ETA, VRAM.
- Resume: find the first missing frame number; check the last written file opens, is larger than 10 KB and has non-zero mean brightness, delete it if broken; `custom_start_frame` = first missing, `custom_end_frame` = min(start + 250, end).
- Success = frame count equals range length, every file opens, no black frames (mean far below the test frame of the same place), no grey checkerboard. Never trust MRQ's `ok`.
- Wait on your own job's exit or a frame counter with file times newer than launch, never on the tail of a shared log: a stale line from a previous run started the assembly on frames still being overwritten.
- Clear the test folder before each test: a range test writes next to old files and an old frame gets picked.
- Re-render after a fix gets a new version (v02); move old frames to `frames_v01/` until the new one is approved.
- Edit handles: 0.5 s before and after for shots that cut in motion, 0.3 s otherwise.
- VRAM: one heavy job on the GPU, close other GPU apps. 4K textures only on heroes in the closest shot, 2K mid, 1K far, no 8K. Peak above 11 GB on a 12 GB card → hide off-screen objects, shrink far textures, else split the shot.
- Encode on CPU while the GPU renders: `ffmpeg -framerate <fps> -start_number <N> -i <shot>.%04d.png -c:v libx264 -preset slow -crf 16 -pix_fmt yuv420p -movflags +faststart out.mp4`. Alpha layer: `-c:v prores_ks -profile:v 4 -pix_fmt yuva444p10le` (ProRes 4444). Contact sheet every 0.25 s: `-vf "fps=4,scale=480:-1,tile=6x4"`. ffprobe after: resolution, fps, frame count.
- Long simulations print step number and time every cycle; estimate time in steady state (0.2 s/step at the start became 22 s/step once rocks piled up; the job ran 7 h 19 min and never finished).
