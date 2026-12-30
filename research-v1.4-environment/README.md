# U06-E — Environment-adaptive foliage density layout (candidate)
![Actual Blender comparison](comparison-ja.png)

A finite selection of previously generated Base/Auth foliage positions in response to neighboring trees and a declared light/space cost. Keeps woody geometry, leaf count, stable IDs, group membership, shape/color and fixed tips. Candidates exceeding 0.45 m displacement are rejected; the remaining discrete candidates are selected groupwise. This is not a new plant growth or radiative transfer law.

The fixture partitions world-space leaf-record centroids into 0.5 m cells. S = cross-tree pairs in the same 3D cell; L = analogous pairs in vertically projected columns; H = record count within specified shade cells; M = moved records. The declared integer cost is 12S+2L+6H+M. It is a proxy objective, not collision count or measured sunlight. Greedy sequential flips must strictly decrease the potential (ties keep the original). Old and new supports both enter the local delta. Nonnegative finite integer potential gives termination; local optimum, not global optimality. Simultaneous independently attractive flips can backfire; this prototype does not commit them together.

| Species | 3D pair proxy | Projected pair proxy | Moved records (3 trees) |
|---|---:|---:|---:|
| Camphor | 5827 → 5225 | 82127 → 77692 | 4088 |
| Pine | 3248 → 2908 | 85917 → 83512 | 1568 |
| Ginkgo | 4613 → 3904 | 54275 → 53659 | 1254 |
| Cedar | 1628 → 1455 | 22008 → 19915 | 919 |

24 scenarios: 4 species × isolated, crowded, added shade, neighbor removal, reversed traversal and explicit foliage-group support removal. All 370 accepted transitions independently recomputed from source record centroids across 8,580 proposals; 2,700 randomized delta checks and five counterexamples. Lean 9 abstract lemmas. Removal releases competition, but the pruning fixture removes leaf-group supports rather than actually cutting and regrowing woody branches. Cedar after pruning includes a counterexample where a component of competition rises slightly although total cost decreases. CPU Blender actual renders of camphor and ginkgo preserve leaf vertex and face counts. Visual effects are intentionally subtle.

Existing plant/environment and space-competition research: [Měch & Prusinkiewicz 1996](https://www.algorithmicbotany.org/papers/enviro.sig96.html), [Palubicki et al. 2009](https://algorithmicbotany.org/papers/selforg.sig2009.html), [TreeSketch 2012](https://www.algorithmicbotany.org/papers/TreeSketch.SBM2012.html). This is a finite composition contract, not a claim of new botanical research.

## Reproduce
In an expendable copy, run `python3 environment_layout.py` with supplied fixture.json. To audit original mesh records and render, generate assets from the existing v1.1 reproduction and set `TSG_SOURCE_ROOT` to that directory. Run `python3 independent_verify.py`, `lean U06Environment.lean`, and optionally `blender -b -t 6 --python-exit-code 1 -P render.py -- camphor ginkgo`. Numeric and render evidence are included. See [Japanese detailed definition](README.ja.md).
