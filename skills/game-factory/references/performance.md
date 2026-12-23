# Performance investigation and repeatable benchmarks

Begin with a player-visible symptom and the affected target. Respect project restrictions on load tests and external services. Use existing evidence for documentation tasks. Never infer a pass from an unmeasured platform.

## Define the experiment

- Record the build and working-tree differences, device, power mode, real GPU or software adapter, driver, runtime, browser, renderer, resolution, refresh rate, quality settings and foreground state. Record client count, room count, density, route, seed, mode and transport. State what is outside the measurement.
- Define the metric and budget before changing code. A 60 Hz presentation has about 16.67 ms per refresh. A 30 Hz simulation advances every 33.33 ms. These are different deadlines. Leave headroom for scheduling, other rooms and platform variation. If no target exists, label an exploratory threshold as proposed.
- Separate a fresh process, first use, warmed steady state and long-session behavior. Document cache conditions. Keep warm-up samples apart. For comparisons use the same fixture and alternate runs, for example A/B/B/A. Retain tails and failures. List sample counts, runs and variation per run. A single trace locates a problem but seldom proves the speedup.
- For a before/after comparison change one factor at a time. Include a correctness check, a visual or audio quality check and a neighboring route. Confirm the result with detailed instrumentation turned off. Report regressions even when the main metric improves.
- To compare graphics changes, replay the same inputs and save the images at the same simulation tick. Measure frame times in runs without pauses for recording. Compare the game state separately: identical end positions prove nothing about image quality. Label software rendering; it says nothing about GPU (graphics card) performance.

## Locate the bottleneck

| Symptom | Controlled experiment | Inspect before changing production code |
|---|---|---|
| Slow first display or scene transition | Separate cold and warm runs with the same destination | Asset read, decode, scene instantiation, upload, first pipeline use, first presented scene and time until control returns |
| Camera judder at stable frame intervals | Move at constant speed with no other actors, then add corrections | Per-frame camera and actor displacement, sample timestamp, physics step, reset behavior and duplicate smoothing |
| Cost grows with actor count | Compare idle, moving, attacking and animated crowds with a fixed camera | AI, spatial queries, animation evaluation, transform uploads, shadows, draw submissions and visibility |
| Cost falls when lowering render resolution | Preserve simulation and object count, vary pixel load only | Fill, overdraw, transparency, post-processing, lighting and bandwidth. Treat the result as a clue and verify with GPU timing where available. |
| Server misses ticks | Separate input, simulation, serialization, compression and fan-out | Tick duration versus start lateness, per-room work, snapshot cadence, queue age, allocations and event-loop delay |
| Slowdown after several restarts | Repeat enter, play, leave and settle from the same start | Retained nodes, listeners, textures, buffers, caches, audio voices, heap trend and stale timers |

### Godot

Compare the script profiler's self and inclusive costs with call counts. Inspect physics time even in headless mode. Compare ticks with and without state packing. Test a single expensive callback separately from thousands of cheap ones. In a rendered build compare the same view at different occlusion, shadow and light settings. Inspect draw calls, visible geometry and overdraw. Try spatially partitioned MultiMeshes for repeated compatible objects or mesh LODs for distance. Check real visibility and transition artifacts. See [Godot performance principles](https://docs.godotengine.org/en/stable/tutorials/performance/general_optimization.html), [3D optimization](https://docs.godotengine.org/en/stable/tutorials/performance/optimizing_3d_performance.html) and [frame pacing](https://docs.godotengine.org/en/4.7/tutorials/rendering/jitter_stutter.html).

For loading pauses in a web export, measure the same scene in a fresh browser profile and after a reload, and read the active renderer and canvas size in the running game. On a level change record the trigger, the largest gap between two browser frames and the first simulation frame separately; also measure the first shot or effect. Several material channels of a GLB file can point to the same image, and reading it back from the GPU (`get_image()`) can stall every time, so reuse the result per texture. Spreading first draws over frames behind the loading screen shortens the longest pause but can delay readiness.

### Three.js and browser GPU work

Use [Chrome Performance](https://developer.chrome.com/docs/devtools/performance/reference) to associate a slow frame with main-thread tasks, garbage collection and uploads. Mark the beginning and end of startup, warm-up, actual input and first effect. Count shader module and pipeline creation before and after the ready marker where the harness permits. Check cold material variants, shadow settings, lighting, morph targets and equipment changes. Confirm that work was eliminated or moved to an acceptable loading window. CPU submission duration, GPU execution and display scanout are distinct.

Track [renderer information](https://threejs.org/docs/pages/Info.html) over a consistent set of passes and reset boundaries. Check the installed revision first. Compare instancing against baseline at actual visibility. For [InstancedMesh](https://threejs.org/docs/pages/InstancedMesh.html), update changed attributes and maintain valid bounds. Recompute bounds when required. Partition by space and shared material. Rigid instancing results cannot establish skinned crowd performance. Test animation rate, shadow cost and culling independently.

### Node.js and hosting

Capture actual tick start intervals and stage durations with a monotonic clock. For Node, [performance hooks](https://nodejs.org/download/release/latest-v24.x/docs/api/perf_hooks.html) expose event-loop utilization and delay. Convert delay histogram values from nanoseconds to milliseconds. Report sampling resolution. Delay includes scheduling effects and cannot be equated to simulation cost. Compare different numbers of rooms at fixed players per room and vice versa. A browser worker needs its own measurements. Keep network confirmation latency separate from server timing.

## Summarize and decide

Use [summarize_timings.py](../scripts/summarize_timings.py) from the skill folder for one homogeneous series at a time. Export UTF-8 CSV with exactly three columns. Each row represents one raw observation, never a precomputed percentile. Use distinct run IDs for different devices, phases or builds and distinct metric names per clock and stage.

```csv
run,metric,ms
A-cold,frame,12.4
A-cold,frame,24.2
A-cold,tick,6.1
A-cold,confirm,51.2
```

```sh
python3 scripts/summarize_timings.py observations.csv --budget frame=16.67 --budget tick=33.33
```

The example is illustrative. The script groups by run and metric and reports the median, nearest-rank p95 and p99, maximum and count strictly over any supplied budget. With few observations a tail percentile may simply select the maximum. Inspect the event at the spike. Do not average percentiles, extrapolate from a tiny sample, combine failed runs with warm runs or infer a verdict solely from the summary. Report the player's experience, the evidence for the suspected cause and the remaining uncertainty.
