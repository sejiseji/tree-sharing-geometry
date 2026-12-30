# Tree Color State Sharing (TCSS) v0.1
2026-12-31 · MIT · A research extension of Tree Sharing Geometry (TSG), connected to Color Sharing Geometry (ATG). [日本語](README.ja.md)

![Summer](results/summer.png)
![Late autumn](results/late.png)

Three different existing broadleaf individuals retain their geometry, material IDs, camera and lighting. Only the color state changes. A conventional shader can produce the same appearance; TCSS defines when response computations can be shared and which supports must be updated. The Godot demonstration itself uses a shader. A performance comparison against direct GPU color evaluation is **not yet performed**.

## 1. Finite model
Let G be the decoded TSG organ IDs, connections, coordinates and source material IDs. X(G) consists of stable polygon-face indices. Each leaf uses its organ centroid; a wood face uses the mean of its vertices as position p(x). Underground roots are not included. Display triangulation preserves source geometry and attributes.

The response key k(x) consists of role, original palette index, individual ID (leaves only), and spatial region. Legal state z combines global season s in 0..255, common light tint d in {0,1,2}, individual response t_i in -128..127 and shading a_j in 0..255 for nonempty fixed 5 m horizontal by 4 m height bands. Supports can overlap. C(x,z) = F(k(x),z). Leaves interpolate between source summer RGB8 B_m and designed autumn A_m with e=clamp(s+truncate(s*t_i/255),0,255); wood uses e=0. Integer tint, attenuation, rounding and saturation are explicit. At s=d=a=0 the source palette is recovered. This is not plant physiology, physical light transport or a perceptually uniform color model.

## 2. Lemmas
- **C01 — color-state separation:** G is invariant under a color-only transition, provided organ set, coordinates, connections and source material IDs are fixed and color does not feed back into geometry.
- **C02 — response equivalence:** given a section representative r satisfying k(r(k(x)))=k(x), exact representative recovery holds if and only if all equal-key pairs give equal colors for every legal state z. Current equal color is insufficient; the implementation key is sufficient, not claimed minimal.
- **C03 — support-local update:** if no factor incident to x changes, its color is unchanged. Recomputing only affected classes agrees with direct evaluation everywhere.
- Counterexamples: equal summer colors can have unequal autumn responses. Leaf abscission changes X(G), invalidating C01's assumptions; support must be rebuilt.

Lean 4.19.0 checks 14 theorems, including the equivalence, locality, restoration and counterexamples. It does not formally verify all Rust or Godot code.

## 3. Evidence
Three distinct TSG broadleaf individuals (broad/open/lean), restored from OCTS/FOCS TSGO02: 20,661 leaves, 336,743 source faces, 662,487 render triangles, 256 response classes. 134 Rust scenarios (128 randomized, six rendered): 45,123,562 exact direct/grouped face-state comparisons. Four Rust tests; independent Python: 2,020,458 face comparisons and 1,536 texture entries, exact.

Changing shade region 13 touches 24 classes and 13,953 faces, spanning the left and middle individuals. Changing only the middle individual response affects 60 classes and 49,752 leaf faces; changing global season affects 169 classes and 185,949 leaf faces, not wood. Common light tint affects all 256 classes.

![Regional shade](results/shade.png)
![Individual phenology](results/individual.png)

CPU-only median of 80 repetitions on Mac M4 Pro, with keys already prepared:
| Operation | ms |
| --- | ---: |
| Direct evaluation of all faces | 1.193459 |
| Generation of 256-entry palette only | 0.001041 |
| Grouped evaluation and full expansion | 0.078208 |
| Local patch key scan and update | 0.000292 |

These are distinct operations, not GPU time or overall speedup. Direct RGBA8 uses 1,346,972 B, while the palette is 1,024 B and static u16 face-class references are 673,486 B. Extra render-vertex UV data is not included. Godot 4.8 Metal keeps a single imported mesh resource and updates the 256-entry palette texture. The exactness result is for input RGB8, not all lit GPU pixels.

## 4. ATG spatial-cost connection
Numerical integration of W3=2 E_u[max dot(u,p) - min dot(u,p)] over each factor's actual spatial support, using 96 and 384 deterministic Fibonacci sphere directions. At 384 directions, shared season W3=34.45221 m, light tint W3=35.68497 m and shade region 13 W3=12.00224 m. The declared factor cost sum W3(S_e) log2(q_e) is approximately 2046.996 m-bit (2047.384 at 96 directions). This is a declared ATG structural cost, not CPU time, memory, perceptual harmony or an exact integration proof. Response classes are not independent sharing factors.

## 5. Reproduction
macOS arm64, Python 3 standard library, Rust, Lean 4.19.0, Godot 4.8:
```sh
LEAN_BIN=/path/to/lean RUSTC=/path/to/rustc sh reproduce.sh
GODOT=/path/to/Godot LEAN_BIN=/path/to/lean RUSTC=/path/to/rustc sh reproduce.sh --render
```
After generation open game/project.godot. Keys 1–6: summer, early autumn, late autumn, common light tint, shade, individual phenology. No aboveground geometry updates. Large generated mesh and compilers/binaries are omitted. Original candidate clean reproduction matched 11 generated-file SHA-256 hashes, including GLB and six palettes; five of six render PNG hashes matched. The initial summer PNG differed, so GPU pixel-exact reproduction is not claimed. Timings vary.

## 6. Limitations and next steps
Couple color support to actual forest growth/environment, update stable-ID supports for birth and pruning, approximate color quantization, LOD color observation, wind/time. The current phenology and shade are designed inputs, not measured biology. Established instanced materials, palette textures and procedural shading overlap this approach; scholarly novelty is unassessed. See [TSG](https://github.com/sejiseji/tree-sharing-geometry) and [ATG](https://github.com/sejiseji/color-sharing-geometry). TSGO02 source input and decoder are retained; no external assets added.
