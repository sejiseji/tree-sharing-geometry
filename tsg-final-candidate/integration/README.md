# Integrated Tree Sharing Geometry research lab

E02 integer transport permits constrain POGS staged geometry, together with local environment cell capacity. One permit grants at most 256 geometry steps, without carry-over or reuse. Radial age is an independent appearance parameter. No feedback from geometry to transport is implemented.

The finite reference and frontier executions agree on all 147,534 grants per scenario. Normal/dry maturity takes 201/226 ticks; dryness combines transport and local soil capacity. The five integrated geometry samples verify 80,778 internal connections (maximum gap approximately 1.145 µm) and 27 exact external seams per sample. The original nine mature mesh-array hashes agree. [Metrics](results/coupled-metrics.json) · [Geometry](results/coupled-geometry-audit.json) · [Independent review](../qa/acceptance-review.ja.md).

The native Godot 4.8 Metal Forward Mobile test on M4 Pro renders 36 trees (three distinct resources repeated 12 times) without shadows or roots. GPU median 3.051–3.264 ms becomes 1.915–1.943 ms with adaptive LOD; triangles 9,664,262 become 5,304,482. Whole-frame time remains approximately 16.65–16.73 ms. Preparation is excluded. [Native metrics](results/native-coupled/metrics.json).

![Intermediate growth](results/native-coupled/coupled-dry-72.png)
![Mature state](results/native-coupled/coupled-dry-226.png)

The lab switches between precomputed snapshots, radial growth, pruning/regrowth and diagnostic forest guide segments. It supports camera, root visibility, wind and adaptive leaf LOD. These do not constitute a fully coupled biological simulation. See root reproduction scripts and the Japanese chapter for scope.
