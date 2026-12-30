# Tree Sharing Geometry v1.7 — dynamic organ forest sharing (DOFS, research candidate)

![48 trees, 150 ticks](media/forest48.jpg)

Finite, deterministic organ graph with environment-dependent new branch/root directions, integer resource allocation, delayed per-organ transport, repeated pruning and reserved regrowth capacity. Direct reconstruction and incremental spatial sharing are compared over 12, 24 and 48 trees. See [Japanese specification and reproduction](README.ja.md).

The 48-tree trial ended with 11,503 organs. Full spatial-index reconstruction visited 1,291,588 organs versus 11,891 birth/deletion updates; audit-inclusive runtime was 12.99 versus 11.68 s in a single run. This is not a GPU benchmark. The 12-tree trials independently replayed 808,301 organ-ticks. Lean proves arithmetic contracts (19 theorems and 2 examples), not refinement of the entire simulator. Growth, resource units and foliage visualizations are deliberately abstract; biological calibration, continuous collision guarantees and integration into the existing Godot runtime remain future work.

![Repeated pruning/regrowth](media/prune-regrow-forest-en.jpg)

Source and regeneration instructions are in the Japanese specification. Prior public tags are unchanged; this is a published research candidate.

Large evidence JSON files are stored as gzip. Run `python3 unpack-evidence.py` to recover verified originals without overwriting existing files.

[MIT License](../LICENSE). The 7.2-second GIF contains 11 actual render snapshots, not continuous-time simulation footage.
