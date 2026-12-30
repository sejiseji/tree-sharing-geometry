# Tree Sharing Geometry v1.9 research — Resource-Adaptive Rendering Selection (RARS / TSG-V05)

![Performance comparison](media/adaptive-performance-en.png)

Adds per-tree mesh reuse, shader-driven wind and seasonal color, faster conservative screen support, predicted camera cells, and an empirically calibrated rendering decision. The v1.8 support bound remains a prerequisite. Native Godot 4.8 Metal Mobile, 12 and 48 distinct growing trees, 29,412 measured test frames, 123 final-pose image comparisons (31,488,000 pixel positions); no RGB change escaped the certified 5% whole-screen support budget. Independent audit of 3,832,216 projected corners, 25,000 exact rational cases, and 15 Lean lemmas. Not a proof of Godot floating-point rendering, visual quality, or real plant growth.

On a new camera route (1,316 frames per forest), the additive resource score (setup + sums of measured render CPU and GPU times) was 1,032 / 1,343 / 979 ms for 12 trees (direct / always certified / adaptive 64 MiB). For 48 trees it was 2,048 / 3,679 / 2,188 / 2,061 ms (direct / always certified / adaptive 64 MiB / adaptive 128 MiB). CPU/GPU can overlap, so this is not wall time or FPS. The longer route had identical selections for the two budgets; two additional 8-frame episodes gave distinct choices: 64 MiB prioritized the proxy (213 ms), 128 MiB prioritized direct (56 ms). These are single-run samples, not statistical equivalence or a universal speedup.

At a distant 48-tree observation, logical leaf vertex storage was 85.0 → 20.3 MiB and Godot-reported buffer memory 64.9 → 21.8 MiB, but process RSS **increased** from 662.9 → 806.7 MiB; total reported video memory stayed at about 244.3 MiB. The logical budget is a preference, not a hard process-memory cap. CPU-side variant retention, audit overhead and allocation need further optimization.

![Native render comparison](media/adaptive-forest-en.png)

The original pilot exposed the cost of repeated camera-cell construction. The optimized camera-axis interval trades tighter geometry for cheaper conservative projection; a wider planned distant cell avoids rebuilds for measured 360-frame paths, while unsupported or uncertain motion uses direct drawing. Prediction never overrides the error contract.

[Japanese definitions, caveats and exact reproduction](README.ja.md). The results archive includes measured samples, native PNGs, all four Godot variants, independent verifier and source provenance. Published as a fixed MIT research release; prior tags and unrelated games are unchanged.


At publication, the RARS stable ID is assigned **TSG-V05** to avoid conflict with the existing V04 (CPFS). No method, code or measured result has changed.
