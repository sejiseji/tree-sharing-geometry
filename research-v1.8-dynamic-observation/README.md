# Tree Sharing Geometry v1.8 research — Dynamic Observation Support Contract (DOSC / TSG-V01-D)

![Native forest comparison](media/dynamic-observation-en.png)

Growing, pruning and regrowing forest snapshots from the pinned v1.7 research are materialized as new Godot geometry. Four leaf levels are chosen per organ group according to conservative projected support size and a 5% whole-screen union budget. A continuous camera cell and an exact, stable-ID geometry payload are both required for reuse. New or modified groups rebuild their envelope; deleted groups are dropped, with their old support included in the leaf-only dirty region.

Godot 4.8 Metal Mobile, 12 and 48 trees, 56 native full/selected image pairs: 14,336,000 pixel positions, no difference outside support, maximum 6,149 changed pixels within the 12,800-pixel budget. All 20 fixed-view leaf-only temporal transitions (5,120,000 pixel positions) were inside the old/new support union. Using only old or only new support missed 208 or 200 changed pixels, respectively. Exact payload or camera invalidation and independent PNG and geometry audits passed. A clean archive replay on the same GPU reproduced both audit JSON files byte-for-byte. Submitted leaf triangles across the comparisons went from 27,124,896 to 11,658,480 (57.0% reduction, not GPU timing).

![Pruning support](media/dynamic-pruning-en.png)

This is a finite primary opaque raster research prototype, not calibrated plant physiology or a general real-time performance or perceptual guarantee. Shadows, reflection, transparent compositing and screen-space effects are excluded. The actual leaf-only temporal bound assumes the same pose, wind phase and background and does not apply to wood changes. A simulated unsupported pass requests the direct mode. The native geometry is a distinct procedural materialization from the previous Blender model. The 19 Lean lemmas cover finite inference rules, not a formal proof of Godot or its floating-point rasterizer.

See [Japanese definition and reproduction](README.ja.md) for the detailed assumptions, tests and limitations. Run the included verification before replaying the Godot project. Source snapshots are extracted from [v1.7-research](https://github.com/sejiseji/tree-sharing-geometry/tree/v1.7-research/research-v1.7-forest-growth). This is a fixed MIT research release.
