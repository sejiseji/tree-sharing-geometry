# TSG v1.6 research — growth and environmental feedback (candidate)

[![Actual growth, pruning and regrowth at accelerated speed](media/growth-pruning-preview.gif)](https://sejiseji.github.io/tree-sharing-geometry/index.en.html#coupled-growth)

[Play the 12.4-second MP4](https://sejiseji.github.io/tree-sharing-geometry/index.en.html#coupled-growth) / [MP4 file](media/TSG-growth-prune-regrowth.mp4) / [日本語](README.ja.md)

This supplemental research candidate connects the existing E01/E02/U03/U04/U05 contracts for three distinct broadleaf individuals, rather than replacing the fixed earlier definitions. It is an abstract, finite geometry and integer-token system for games, **not calibrated plant physiology, physical water transport or biological growth time**.

![Growth at matched tick 96](media/coupled-growth-en.jpg)

## Contracts

- Root-tip and leaf demands come from the previous committed growth state. The shared soil and vertical light-column model allocates exactly in rational arithmetic. A declared nursery root supply is used until three root sites grow. Convert to bounded abstract uptake (maximum 18) and production allowance (maximum 5).
- Independently accounted W and C travel through root, trunk and crown reservoirs with one-tick latency; a new send cannot arrive in the same tick. Initial W/C reserves are explicit, water capacities 32/24/24; overflow is an external sink. Paid prefix growth uses up to 128 stages per token, without carrying unused permits. Separate paid radial growth consumes its own W/C (60 stages, bounded common scale from 650/1024 to 1). Trunk reserves and crown production-dependent release resolve an observed seedling carbon-exhaustion counterexample.
- Dry central soil at ticks 24–99, then again 209–256, with shading 213–236 in the stressed case. Both cases prune at tick 205. A separate regrowth guide is generated once from local leaf-occupancy candidates and valid sockets. Retained geometry and IDs remain unchanged by pruning; the new guide uses fresh IDs. Environment feedback determines growth progress, not continuous selection of new branch directions. Three role-level reservoirs are an abstraction, not organ-level transport. A stale branch-transfer test is a future-extension fixture, not the current runtime path.

![Pruning and regrowth](media/coupled-pruning-en.jpg)

## Measured finite results

- Initially 25,151 organs; after pruning 25,417. 84 woody organs and 438 leaves removed; 141 woody organs and 647 leaves inserted.
- 589 total ticks, 253,600 ordered growth grants, 3,534 independent per-resource balance checks. Full/direct and cached/ready-frontier histories match; a separate implementation replays all grants and resource ledgers.
- At tick 96, middle tree crown stages 26,422 normal / 1,831 drought; root stages 3,653 / 393; paid radial stages 60 / 0. First maturity in 192 / 195 ticks; full regrowth in 272 / 317 ticks. Fixed mature guides converge; real plants are not predicted.
- 15 Lean arithmetic lemmas checked, not a formal refinement of the whole runtime. 18 matched actual-render states and independent socket checks, mature geometry matches retained/new source guides. Clean re-run reproduced five principal history/catalog/verification files byte-for-byte.
- Audit-inclusive Python times (one run, not a general speed claim): normal direct 4.14 s / cached 3.09 s; stressed 4.85 s / 3.55 s. Excludes geometry regeneration and rendering.

## Godot integration and limits

Four revisions of the stressed trees × 3 distances × 2 proxy modes, plus two proxy candidates for a 12-tree arrangement: actual Godot 4.8 Mobile Metal/M4 Pro, 900×600, fixed wind phase. Predeclared image acceptance thresholds: mean RGB channel error ≤1 (8-bit), fraction of pixels with maximum channel error >16 ≤0.5%, and any changed pixels ≤5%. 17/26 candidates accepted; all near views reject. The 12-tree middle representation passes, reducing rendered primitives from 2,651,502 to 1,998,926 (~25%). GPU medians direct 1.63–4.09 ms vs middle 1.17–1.46 ms, with trial-order/synchronization variation. No general speed, frame-rate or memory saving claim; generated GLBs are ~34–69 MB per revision and not distributed. The fixed-observation test checks revision, asset, pose, phase, FOV, viewport and placement (numerical pose comparison); stale/unsupported conditions revert to direct. Five invalid cases refused; repeated forest capture remains within measured thresholds. Ordinary interactive preview uses direct geometry. Arbitrary free-view quality is not certified; the v1.5 continuous-view support-bound profile is separate.

## Reproduction

[Recorded evidence](evidence/) and [input guides](tsg-individual-environment/results/) are included. In a new working copy:
```sh
BLENDER=/path/to/blender LEAN=/path/to/lean python3 reproduce.py
```
Optional flags: `--render` (Blender comparison and macOS Swift figures), `--video` (actual render frames and macOS H.264/GIF encoding), `--gpu` (native Metal Godot window; set GODOT). The video is 72 actual frames, 800×960 H.264 at 30 fps, 12.43 seconds, silent, no AI-generated video. The GIF is a resized preview of those frames. Outputs are regenerated in the working copy. Fixed earlier tags are retained. MIT license.
