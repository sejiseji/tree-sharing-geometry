# Tree Sharing Geometry (TSG) v1.0
AI-assisted finite discrete 3D modeling research prototype. The crown and the root system share one ordered tree/DAG representation. See [Japanese definitions, evidence, results and limitations](README.ja.md).

Three operators: exact subtree interning (STS), conditional growth memoization under a bounded integer resource model (CGS), and transactional occurrence-path copying (PCS). The demo uses three stylized profiles (cherry, Japanese black pine inspired, weeping willow inspired), original/2-step growth/pruned variants, and foliage/skeleton views. Growth budgets are an abstract accounting exercise, not physiological simulation. Tree-part instancing and DAG compression are well-established prior art. No claim of scientific novelty or general speedup is made.

`python3 reproduce.py` checks debug/release Rust tests, Lean, deterministic output and an independent Python checker; `--render` adds native Godot captures. Run `godot --path game` after generating data. Mac tested only. Not published.
