# Unreal pitfalls: trap, then fix

Part of cgi-shot.md. Distilled from a production method for photoreal 3D shots; engine notes refer to Unreal Engine 5.6 to 5.8. "(unverified)" marks items the method itself had not confirmed; test them on your build.

Path Tracer setup
- Path Tracer missing from menus and MRQ → project builds SM5 only → `DefaultEngine.ini`: `+D3D12TargetedShaderFormats=PCD3D_SM6`.
- Chips, dents and cast texture vanish only in Path Tracer (flat gears) → it traces Nanite's simplified fallback mesh → `r.RayTracing.Nanite.Mode=1` and `r.RayTracing.Nanite.CutError=0`, in the ini and again in MRQ Console Variables.
- Path Tracer with `Nanite.Mode 1` runs out of VRAM (seen even on 24 GB) → extra BLAS copies → on heavy meshes set Ray Tracing Fallback Relative Error = 0 in the Static Mesh editor (unverified), hide everything off-camera.
- Sky lights the scene twice, HDRI background looks flat and bloated → HDRIBackdrop double-counts in Path Tracer → use Sky Light, `source_type = SLS_SPECIFIED_CUBEMAP`, cubemap 512, `real_time_capture = False`; build the visible background from models.
- Rect and point lights with radius invisible to camera → `r.PathTracing.VisibleLights` hides them by default → set 2 for a visible sky; make visible lamps an emissive mesh plus a real light.
- Interiors render much slower → diffuse BaseColor near 1.0 makes long paths → keep BaseColor below 0.8.
- Fireflies → small, very bright lights and emissives; the denoiser does not remove them → bigger source, lower intensity; do not raise Max Path Intensity above default.
- Thin strands and translucent layers render dark → translucent/additive behave differently in Path Tracer → opaque Masked material, fake transparency with fine mask noise.
- Glass does not refract → wrong mode → Translucent, Surface Forward Shading, Index of Refraction method, Opacity 0; thin glass = Thin Translucent; caustics only via `r.PathTracing.ApproximateCaustics 1`.
- White rectangles of lamps in glass → large rect in front of glass with camera on the mirror direction → move fill behind camera or inside the case, change the camera path.
- `DXGI_ERROR_DEVICE_REMOVED` → driver reset on timeout → `r.PathTracing.FlushDispatch 1`, then lower `r.PathTracing.DispatchSize` (default 2048); do not edit TdrDelay in the registry.
- Crash with "BLAS scratch buffer" → `r.RayTracing.Geometry.MaxBuiltPrimitivesPerFrame 100000` (forum tip, unverified).
- Editor viewport smears Niagara, WPO and moving lights in Path Tracer → viewport does not compute sub-frames → judge motion only from MRQ output.
- Aperture will not close past f/22 so a small object is never fully sharp → CineCamera `LensSettings.MaxFStop` defaults to 22 → raise `max_f_stop` (64-90 for macro, unverified on 5.8).
- Jittering coordinates, near-plane clipping, broken DOF at nanometre scale → float precision → build each scale level as its own scene with the hero at 10-100 cm.
- Fog conflict in the source (check): one note says `ExponentialHeightFog` with volumetric fog shows in Path Tracer from density 0.14-0.2 in a 13 m hall with `r.PathTracing.HeterogeneousVolumes 1`; a later test found UE 5.8 Path Tracer drew density 0.02 and 2.0 identically. Safe route from the later test: render fog, water and dusty light beams in Lumen (MRQ deferred) and match them to Path Tracer frames in the grade. Test on your build.

MRQ quality and random bad frames
- MRQ output looks worse than the viewport → MRQ defaults are not cinematic → Game Overrides cinematic mode (`sg.*` = 4), `r.ScreenPercentage 150`, 64 warm-up frames in cinematic mode.
- For LOD pops use MRQ "Use LODZero" cvars: `r.ForceLOD 0`, `r.ParticleLODBias -10`, `foliage.DitheredLOD 0`, `r.SkeletalMeshLODBias -10`.
- Grey checkerboard on some objects → texture imported in the same session still compiling → `Editor.AsyncTextureCompilation 0`, `Editor.AsyncStaticMeshCompilation 0`; in `MoviePipelineGameOverrideSetting`: `texture_streaming = DISABLED`, `flush_streaming_managers = True`, `flush_grass_streaming = True`.
- Four copies of a fast arm, flickering background → MRQ denoises every sub-frame separately, then adds post blur → `reference_motion_blur = True` on `MoviePipelineDeferredPass_PathTracer` whenever temporal > 1.
- Odd first frame with temporal > 1 → Sequencer tracks start exactly on frame one → extend tracks one frame before the range start.
- Part of the text or engraving missing on the first frames → warm-up too short with many Text3D actors → `engine_warm_up_count` 80 (16 was not enough; seen in Lumen, unverified in Path Tracer).
- `render_warm_up_count` renders and throws frames away, each costs a full Path Tracer frame (unverified) → keep it 2-4, only for virtual textures and GPU particles.
- White flash in Lumen renders → `r.Lumen.Reflections.AsyncCompute 0`.
- Lumen echoes/ghosting in MRQ (forum preset): Spatial 2, Temporal 16, Override AA on with method None, `r.MotionBlurQuality 4`, `r.MotionBlurSeparable 1`. Volumetric fog ghosting: `r.VolumetricFog.HistoryWeight 0` for the render (unverified).
- Lumen light leaks: walls at least 10 cm thick, closed meshes, Distance Field Resolution Scale 1.5-2.0; tiny meshes black in reflections → raise Lumen Scene Detail or use Hit Lighting for Reflections.
- Anti-aliasing: `override_anti_aliasing = True`, method `AAM_NONE` at 8+ total samples.
- Denoiser: spatial NNE (`r.PathTracing.Denoiser 1`). Do not use the NFOR temporal denoiser: 2.6× slower, worse error, shifts the image 2 frames, loses first and last frames of a job.
- Frame-to-frame jumps at a render-chunk boundary → Niagara/Chaos re-simulate from mid-shot without a cache (unverified) → bake Niagara Sim Cache and Chaos Cache before rendering; review every chunk join as a cut.
- Particles visible where the emitter no longer is → already-emitted world particles keep falling → hide the actor in the level or move it by keys (in the source pipeline the Sequencer visibility track did not take effect); verify the rendered frame, not the spec.
- Rain appears in the first 1.5 s even though the emitter is "parked" → Niagara emits at the level position before Sequencer moves the actor → keep such actors parked in the saved level, let the sequence move them in; check the first frame of every take.
- An object slides into view from under the floor before it appears → two keys ("hidden" at frame 0, "in place" at shot start) interpolate over seconds → put the "hidden" key one frame before the appearance.
- Two switch keys collapse onto one frame (53.65 and 53.66 s both rounded to the same frame) → place switch keys on adjacent frames (+3 parked, +4 in place) and assert the frame numbers differ.
- Static actor ignores sequence keys; Interchange `import_scene` actors are Static → set Mobility to Movable on every component of the branch before keying.
- MPC keys via `add_scalar_parameter_key` do nothing → time is in ticks, 24000 per second → tick = frame × 24000 / fps (×1000 at 24 fps, ×960 at 25).
- GPU emitter clipped → GPU emitters need fixed bounds. Light Renderer, Ribbon, events and Data Channel Write are CPU-only.
- Deterministic animation: drive everything from frame number and seed, never from wall-clock time.

Fixed frame rate
- One fps number for the whole project: `FixedFrameRate` in `DefaultEngine.ini`, sequence Display Rate, simulation bake, MPC ticks, camera checks, ffmpeg and ffprobe. Read the real edit timeline fps before the first frame; check with ffprobe after render.
- USD: `TimeCodesPerSecond` and `FramesPerSecond` = fps.

Sky, clouds, water, planets
- Use built-in SkyAtmosphere, VolumetricCloud and volumetric fog; a flat empty sky reads as CG.
- Ultra Dynamic Sky in MRQ: Project Mode `CINEMATIC_OFFLINE`, Volumetric Cloud Rendering Mode `FULL_CINEMATIC_QUALITY`, Cloud Speed 0, Apply Exposure Settings off (camera controls exposure), Dust Amount strictly 0..1 (1.0 darkens, 1.5 is black). Settings live on the actor and must be saved with the level: MRQ renders the saved map.
- Ocean water materials flood beyond a small pool mesh → for a pool use your own Single Layer Water material without WPO.
- Coloured wavy streak under water above a thin object → screen-space reflections of the water underside → render the underwater part with `r.Lumen.Reflections.ScreenTraces 0` and `r.SSR.Quality 0`.
- GPU hang in TranslucencyLightingVolume during MRQ warm-up → a 4.2 × 4.2 m rect light with 88° barn doors plus translucent water and volumetric fog → under water use point/spot lights with soft radius; kill and restart the editor, waiting does not help.
- Rebuilt water material turns grey ("only one Single Layer Water Material node") → rebuild under a new name and check `get_statistics().num_pixel_shader_instructions > 0`.

Materials and import
- Mesh covered in grey world grid → material failed to compile → after every build check `get_statistics`: texture samples > 0; causes seen: `TextureSampleParameter2D` without a default texture, sampler type ≠ compression (TC_MASKS → SAMPLERTYPE_MASKS, sRGB → COLOR), RGBA output wired into UV.
- Light colour wrong (warm lamp blue) → positional `unreal.Color(255,170,95,255)` reads as (b,g,r,a) → always `unreal.Color(r=..., g=..., b=..., a=255)`. Aim lights with `find_look_at_rotation`; positional `Rotator(*tuple)` takes roll first.
- Manual exposure gives a black frame → Apply Physical Camera Exposure on → set it False, drive brightness by EV bias.
- Emissive renders black (0.03) → under manual exposure visible = emissive × 2^EV (≈0.07 at −3.6 EV) → set emissives 12-14× brighter than they should look.
- Clear coat turns colours white in 5.8 → Substrate is on → use low roughness and high specular instead.
- Vertex colour from USD arrives gamma-encoded (0.2 read as 0.5) → `pow(VC, 2.2)` in the material.
- Ground texture 6144 px gets no mips → moiré grid → only 4096 or 8192.
- Mirrored logo / mirrored map → USD and OBJ importers mirror the Y axis; double mirroring flips the result → write meshes once in source right-handed coordinates and verify with a recognisable top view.
- STEP: use Datasmith CAD Importer (Interchange STEP is experimental); STEP is in mm, Unreal in cm → set scale, then measure a known edge. Tessellate fine only parts in the closest shot; enable Nanite by script after import.
- glTF/glb with Draco compression will not import → open in Blender, re-export uncompressed, fix real size there.
- Blender export loses materials unless they are node materials; give each role material its own colour or the USD import merges identical UsdPreviewSurface materials into one.
- FBX from Blender flips V for planar projection: v = (y_unreal + H/2)/H.
- Interchange `import_scene` is asynchronous → wait until `is_interchange_active()` is false, otherwise zero new actors.
- Unsaved script edits are lost when another level loads → end every build step with a level save.
- `merge_static_mesh_actors` needs `spawn_merged_actor=True`, and the result lives only in memory → save it immediately.

Running renders from scripts
- Editor closes right after the script, no frames → `-ExecutePythonScript` does not wait for MRQ → launch with `-ExecCmds="py <script>"`.
- Editor hangs after "Log file closed" (once 30 min) → kill the process 15-20 s after your done-marker file.
- Full render gives one frame → new job inherited the custom range of the last test → set `use_custom_playback_range = False` explicitly.
- One frame fewer than expected → `custom_end_frame` is exclusive (range 8,46 gave 38 frames) → end = last wanted + 1.
- MRQ cannot resume (`-MovieStartFrame` ignored in 5.1+) → set `custom_start_frame` to the first missing frame.
- MRQ crashes after 1-2 h with growing memory → spatial-sample memory is not freed → 250-frame chunks in separate processes, low spatial, high temporal.
- Editor Python keeps `os.environ` between runs → a debug flag from one run silently affects the next → read parameters with `os.environ.pop` and clear your prefix before each run.
- Editor Python has no numpy → compute heights and heavy maths outside, pass a file.
