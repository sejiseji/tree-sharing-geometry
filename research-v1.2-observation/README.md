# Four-stage observation contract (V01-B) — TSG v1.2 research

[![Actual cedar render: reference and selected far foliage](media/far-comparison-en.png)](https://sejiseji.github.io/tree-sharing-geometry/index.en.html#four-stage)

[Watch the 3.27-second actual Godot comparison](https://sejiseji.github.io/tree-sharing-geometry/index.en.html#four-stage) · [日本語の詳細定義](README.ja.md) · [Evidence](evidence/verification.json)

This additive research release selects among full geometry (L0), leaf LOD (L1), hybrid opaque/cutout crown patches (L2), and sparse area-compensated foliage (L3). Each retained L3 leaf is scaled around its own center by the square root of original/selected group record counts, capped at 2.05. The source organ state and woody geometry are unchanged. Mere thinning failed the quality criteria.

Projection thresholds (enter/retain in pixels): L1 650/750; L2 250/300; L3 95/115. Tested against explicit finite-state budgets for leaf-mask IoU (.78/.72/.46), absolute screen RGB difference >20/255 (1%/.8%/.3%), gap loss (8%/14%/20%) and mean union RGB difference (.14/.15/.18). The inflated enclosing sphere gives a conservative projected-size criterion, not a general screen error bound. The certificate identifies the exact tested assets, renderer, view, clock, and pass. Unseen views, shadows and reflection requests fall back to full geometry; reflection was tested as a request flag, not a physical reflection render. Local certificate integrity and the same rendering environment are assumed.

Of eligible representations, choose minimum leaf triangle count (not a proven wall-time minimum). Safe coarsening requires two successive observations and four-observation cooldown after refinement. Before coarsening the mode-to-mode pixel difference must be ≤.8%; immediate safety recovery can exceed that bound. The growth state and common wind clock are unchanged; the sparse tier keeps only common wind motion. No guarantee of identical vertex trajectories or no popping.

| Species | L0 / L1 / L2 / L3 selections (53 observations) | Switches before / after dwell |
|---|---|---|
| Camphor | 17 / 24 / 11 / 1 | 15 / 7 |
| Pine | 53 / 0 / 0 / 0 | 0 / 0 |
| Ginkgo | 17 / 28 / 8 / 0 | 14 / 10 |
| Cedar | 23 / 3 / 14 / 13 | 6 / 6 |

All 212 runtime observation images matched their certified or newly rendered direct reference SHA-256. All 16 held-out conditions selected full geometry. Fifteen Lean theorems concern abstract eligibility/cost/state preservation; 12,288 finite policy cases and all selected states were independently checked. A separate clean cedar run yielded 302 identical PNG hashes and identical certificate rows and selection sequence.

Cedar foliage triangles: 579,488 / 144,872 / 63,455 / 37,688. In a separate 49-observation single-tree ABBA route, total rendered primitives (including wood) dropped 29,126,874 → 13,555,164 (~53.5%). Sums of sampled GPU times were 26.17–46.08 ms direct and 31.89–32.52 ms adaptive, with overlapping ranges; no consistent speedup or FPS claim. Selection/mesh-swap median 61–62µs, max 537µs. Device M4 Pro, Godot 4.8 Mobile Metal, 720×720. Calibration costs, resident asset memory, free-camera image bounds and forest-wide budget scheduling remain open. Pine was correctly rejected by the budgets.

Generate v1.1 assets from the pinned input data first. The new work directory must not exist; use BLENDER/GODOT environment variables as needed:
```sh
python3 reproduce.py --assets /path/to/v1.1-generated --work /path/to/new-work
python3 reproduce.py --assets /path/to/v1.1-generated --work /path/to/new-cedar --species cedar
lean lean/FourStage.lean
```

See the Japanese specification for exact metrics and boundaries. Evidence includes all selected states, finite certificates, benchmarks, render SHA-256 inventory and failed candidate records. Generated full meshes/images are recreated locally; video uses real Godot frames with enlarged center crops and actual-view insets. MIT. This is research with known LOD/HLOD/impostor techniques, not a claim of academic novelty or plant physiology.
