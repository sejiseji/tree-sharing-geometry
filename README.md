# Tree Sharing Geometry (TSG)

**Shared tree structures, individual growth, and view-dependent rendering for games and visual media.**

[![Three individuals, 30 generations, actual renders](docs/media/whole-growth/long-growth-preview.gif)](https://sejiseji.github.io/tree-sharing-geometry/index.en.html#whole-growth)

**Group extension, pruning and a common whole-tree growth clock (research)** — 25,628 organs across three individuals, 23,125 discrete cut positions, four descendant generations and concurrent regrowth/crown growth in separate studies. G05: 85 attachments and 680 grant checks. G06: 30 actual parent-to-child generations in both lineages across three individuals. Biological calibration and full integration remain unverified. [Videos and results](https://sejiseji.github.io/tree-sharing-geometry/index.en.html#whole-growth) · [Definitions and reproduction](research-g01-g06-whole-growth/README.md)

<!-- research-presentation-summary -->

## Research at a glance

**Separate reusable tree structure from individual growth and observation.**

| Evidence and scope | Details |
|---|---|
| Evidence and conditions | G06 independently checked 1,100 connections across 30 generations of three individuals. G08 matched direct, shared and reverse enumeration over 12 conditions and 288 times. [Fixed evidence](https://github.com/sejiseji/tree-sharing-geometry/blob/820120cb2aef08ea74d9b82c4fb5f1da61813a18/research-g08-real-anchors/README.md) |
| Scope | Finite model evidence only. Plant growth rates and physiology, continuous 3D collision and general speedup are not guaranteed. |

[![Shared computation concept diagram](docs/presentation/overview-en.svg)](https://sejiseji.github.io/tree-sharing-geometry/index.en.html#research-model)

*Concept diagram: separate reusable rules from individual states. G06 and G08 are distinct finite tests.*

[Explore the figures and results](https://sejiseji.github.io/tree-sharing-geometry/index.en.html#whole-growth) · [Evidence and limitations](https://sejiseji.github.io/tree-sharing-geometry/index.en.html#g08) · [Definitions and structure](https://sejiseji.github.io/tree-sharing-geometry/index.en.html#research)

[Presentation design reference](docs/PRESENTATION-DESIGN.md)

<!-- /research-presentation-summary -->

[![G07 finite-model comparison at equal scale](docs/media/g07/comparison.png)](https://sejiseji.github.io/tree-sharing-geometry/index.en.html#g07)

**G07: research informed by game application** — Integrates initial and new branch radial growth, joint resource/space resolution and repeated pruning in a common clock. Three synthetic shapes × two resource regimes × two cut timings: 288 ticks exactly agree across direct, shared and reverse-enumeration models. Six EASY trials permit recutting and regrowth; finite resources do not reach recutting within 24 ticks. Independent replay of 360 ticks; Lean 14 lemmas and 5 examples. A 2D integer model, not calibrated biology, continuous 3D collision, runtime acceleration or game integration. [Figure and results](https://sejiseji.github.io/tree-sharing-geometry/index.en.html#g07) · [Definition and reproduction](research-g07-frozen-growth/README.md)

[![G08 renders of three existing trees](docs/media/g08/G08-ThreeTrees-en.png)](https://sejiseji.github.io/tree-sharing-geometry/index.en.html#g08)

**G08: 3D attachment, radial growth and recurrent pruning** — Preserve 3,462 embedded old-branch centre attachments, transport new buds to their parent surface vertices. 12 conditions, 288 matching ticks; independent checks of 857 new anchors, 4,300 new rings, 47,112 grants and six recuts followed by new growth. Blender readback error ≤0.481 μm; Lean 10 lemmas. Root dynamics, old-axis elongation, continuous collision and biology out of scope. [Actual render video and comparison](https://sejiseji.github.io/tree-sharing-geometry/index.en.html#g08) · [Definition and reproduction](research-g08-real-anchors/README.md)

<a href="https://sejiseji.github.io/tree-sharing-geometry/index.en.html#tcss"><img src="docs/media/tcss-v0.1/summer.png" width="49%" alt="Summer render"> <img src="docs/media/tcss-v0.1/late.png" width="49%" alt="Late autumn render"></a>

**TCSS v0.1 — Tree Color State Sharing (connection to ATG)** — Fixed individual geometry, 336,743 faces reconstructed from 256 color-response classes. 45,123,562 exact direct comparisons. GPU performance versus a conventional shader remains untested. [Definition, evidence and reproduction](research-tcss-v0.1/README.md) · [Six actual renders](https://sejiseji.github.io/tree-sharing-geometry/index.en.html#tcss)

[![Actual Godot renders of 48 trees](docs/media/v1.9-adaptive-forest/adaptive-forest-en.png)](https://sejiseji.github.io/tree-sharing-geometry/index.en.html#adaptive-forest)

**v1.9 research — Resource-Adaptive Rendering Selection (RARS)** — 29,412 measured test frames and 123 image comparisons within the 5% screen-support budget. Distant 48-tree buffer memory: 64.9 to 21.8 MiB, while process RSS rose from 662.9 to 806.7 MiB. The policy also selects direct rendering depending on speed and memory objectives. [Definition, measurements and reproduction](research-v1.9-adaptive-forest/README.md) · [Visual overview](https://sejiseji.github.io/tree-sharing-geometry/index.en.html#adaptive-forest)

[![Measured setup, CPU, GPU and memory comparison](docs/media/v1.9-adaptive-forest/adaptive-performance-en.png)](https://sejiseji.github.io/tree-sharing-geometry/index.en.html#adaptive-forest)

[![Actual Godot renders of 48 trees](docs/media/v1.8-dynamic-observation/dynamic-observation-en.png)](https://sejiseji.github.io/tree-sharing-geometry/index.en.html#dynamic-observation)

**v1.8 research — Dynamic Observation Support Contract (DOSC)** — Four leaf levels on growing 12- and 48-tree forests. All 56 image comparisons were within a 5% screen-support budget; 20 leaf-only temporal transitions had zero differences outside support. Leaf triangles decreased 57.0% (not GPU time). [Definition, measurements and reproduction](research-v1.8-dynamic-observation/README.md) · [Visual overview](https://sejiseji.github.io/tree-sharing-geometry/index.en.html#dynamic-observation)

[![Old and new supports after pruning](docs/media/v1.8-dynamic-observation/dynamic-pruning-en.png)](https://sejiseji.github.io/tree-sharing-geometry/index.en.html#dynamic-observation)

[![Actual 3D render of 48 trees after 150 ticks](docs/media/v1.7-forest-growth/forest48.jpg)](https://sejiseji.github.io/tree-sharing-geometry/index.en.html#forest-growth)

**v1.7 research — Dynamic Organ Forest Sharing (DOFS):** individual growth, repeated pruning and regrowth in 12-, 24- and 48-tree forests. 48 trees with 11,503 organs; spatial-index reconstruction visits 1,291,588 → 11,891 incremental updates, exactly matching the direct state. 19 Lean theorems; 808,301 independently replayed organ-ticks. Finite model and actual Blender rendering, not biological calibration or Godot integration. [Definition and reproduction](research-v1.7-forest-growth/README.md) · [Visual overview](https://sejiseji.github.io/tree-sharing-geometry/index.en.html#forest-growth)

[![Eleven actual render snapshots of a 12-tree forest growing and recovering from pruning](docs/media/v1.7-forest-growth/forest-growth-preview.gif)](https://sejiseji.github.io/tree-sharing-geometry/index.en.html#forest-growth)
[![Repeated pruning and new branch growth in two central trees](docs/media/v1.7-forest-growth/prune-regrow-forest-en.jpg)](https://sejiseji.github.io/tree-sharing-geometry/index.en.html#forest-growth)

*7.2-second loop of 11 rendered snapshots, not continuous-time simulation footage.*

[![Actual 3D growth, pruning and regrowth timelapse](docs/media/v1.6-coupled-growth/growth-pruning-preview.gif)](https://sejiseji.github.io/tree-sharing-geometry/index.en.html#coupled-growth)

**v1.6 research — Coupled growth and environmental feedback:** an abstract finite model where root drought affects crown and radial development, and a new branch grows after pruning. 253,600 independently replayed grants, 15 Lean lemmas, fixed-observation Godot checks. [Watch the 12.4 s video and figures](https://sejiseji.github.io/tree-sharing-geometry/index.en.html#coupled-growth) · [Definition, checks and reproduction](research-v1.6-coupled-growth/README.md)



[![Animated Godot comparison of four tree species: full geometry (top), hybrid patch rendering (bottom)](docs/media/watch/readme-motion.gif)](https://sejiseji.github.io/tree-sharing-geometry/index.en.html#watch)

*Actual Godot footage, rearranged into a 2.4-second loop: camphor, pine, ginkgo and Japanese cedar. Top: full geometry; bottom: opaque + cutout patches. Same local wind phase, fixed view. This is a comparison of representations, not an automatic LOD transition.*

**[Watch the complete 13.5-second comparison →](https://sejiseji.github.io/tree-sharing-geometry/index.en.html#watch)** · [Lightweight MP4](docs/media/watch/comparison-en.mp4) · [日本語](README.ja.md)

[![Three different individuals from one broadleaf generator](docs/media/individual-environment/individual-comparison-en.jpg)](https://sejiseji.github.io/tree-sharing-geometry/index.en.html#individuals)

**Individual-tree recheck:** mixed leaf cells 35→9, root cells 17→10; normal/dry maturity 117/145 ticks. [Figures and reproduction](research-individual-environment/README.md)

**v1.2 research — four-stage automatic observation selection:** all four modes exercised by camphor and cedar; uncertified conditions revert to full geometry. 212 runtime render comparisons; 302 matching images in fresh cedar reproduction. [Watch the 3.27 s comparison](https://sejiseji.github.io/tree-sharing-geometry/index.en.html#four-stage) · [Definition and evidence](research-v1.2-observation/README.md)

**v1.5 research — Continuous-view support budget:** 256 single-tree and 24 forest comparisons; no changed RGB pixels outside the certified support under declared rendering conditions. Not an arbitrary-view perceptual-quality guarantee. [Definition, comparisons and reproduction](research-v1.5-continuous-view/README.md)

**v1.4 research — Environment-adaptive foliage density:** 24 scenarios, four species, 370 accepted transitions checked against independent full-field evaluation. Discrete choices retain leaf counts, wood and fixed tips. [Figures and definition](research-v1.4-environment/README.md)

**v1.3 research — Complex Phase Factor Sharing (CPFS):** CPU evaluation of the common temporal wind factor improved; cedar GPU texture approach slowed down and is not adopted by default. [Actual renders, definition and counterexamples](research-v1.3-complex-phase/README.md) · [Visual guide](https://sejiseji.github.io/tree-sharing-geometry/index.en.html#complex-phase)

In the separate 16-tree cedar benchmark (65 m, M4 Pro, shadows off), median GPU time fell from 2.22–2.36 ms (leaf LOD) to 1.29 ms (hybrid patches); the leaf-mask IoU changed from .902 to .885. Results differ by species and view.

[![Four species, four representations: actual Godot renders](docs/media/canopy/01-species-en.png)](https://sejiseji.github.io/tree-sharing-geometry/index.en.html#canopy)

[Definitions and glossary](GLOSSARY.md) | [Limitations](LIMITATIONS.md) | [Release checklist](RELEASE-CHECKLIST.md) | [Reproduction / 再現](REPRODUCTION.md)

Original videos: [English](research-v1.1-canopy/media/video/TSG-canopy-comparison-en.mp4) / [日本語](research-v1.1-canopy/media/video/TSG-canopy-comparison-ja.mp4) / [Caption-free](research-v1.1-canopy/media/video/TSG-canopy-comparison-clean.mp4) (silent).

TSG is an AI-assisted research prototype for finite three-dimensional tree modeling in games and visual media. It treats trunks, branches, leaves and underground roots as a connected composition, while separating **shareable structures or computations, individual state, and view-dependent representations** through explicit contracts.

The project does not claim to replace established plant modeling, DAG compression, instancing, level-of-detail systems, or image-based rendering. Early skeletal trials yielded visually unconvincing results. Later trials build on the earlier Canopy meshes, their organ-level geometry rules, explicit attachment conditions, independent measurements, and rendered comparisons.

## Definition map and visual guides

![Individual structures and roots](docs/media/individual-environment/individual-structure-en.jpg)

![Neighborhood response](docs/media/individual-environment/environment-en.jpg)

![Growth under drought](docs/media/individual-environment/growth-en.jpg)

![Published v1.0 definition map](docs/media/v1-overview/04-definition-map-en.png)

Explanations using actual renders: [trunk, branches, leaves and roots](docs/media/v1-overview/01-structure-en.png) / [environment, growth and pruning](docs/media/v1-overview/02-environment-growth-en.png) / [view-conditioned LOD and depth proxy](docs/media/v1-overview/03-observation-en.png). [Figure sources and regeneration](docs/media/v1-overview/SOURCES.md).

### v1.1 research preview

[Canopy density layout and view-conditioned LOD](research-v1.1-canopy/README.md) adds four-species render and performance comparisons, as well as an [extended definition map](docs/media/v1-overview/05-definition-map-candidates-en.png). The v1.0 pinned tag is preserved; four-stage automatic switching was a design candidate in v1.1; see the new v1.2 research above.

## 1. Common model

An individual tree has state `S_i = (T_i, B_i, L_i, R_i, E_i, X_i)`:

- `T`: trunk centerline, cross-section radii, pose and local geometry.
- `B`: branch parent, attachment socket, branching and local geometry.
- `L`: leaf attachment, density, orientation, shape and color.
- `R`: root boundary with trunk and exposed roots, underground geometry and connectivity.
- `E`: finite light, space and soil demands, supplies, competition and dependencies.
- `X`: the individual's world transform.

The finite structure has organ IDs, units, parent relations, sockets and attributes. Components being separately stored does not mean that arbitrary substitution is valid. Attachment contracts and complete environment dependency keys must be checked. Individuals can share a connectivity template while retaining distinct coordinates, shapes and colors.

An observation contract `O` (camera position and orientation, field of view, resolution, light, time, occlusion and evaluation target) selects a rendering representation without modifying stored growth state. Shadow, reflection and additional camera observations need their own contracts.

Updates follow a snapshot, pure proposals, competition or allocation, and commit pattern. Sharing a local proposal is not permission to duplicate each individual's allocated resources or history.

## 2. Composition

| Family | Definitions |
|---|---|
| Structure | C01 STS Subtree Sharing; C02 OCTS Organ Connectivity Template Sharing; C03 FOCS Forest Organ Contract Sharing |
| Update | U01 PCS Path-Copy Sharing; U02 CGS Conditional Growth Sharing; U03 POGS Progressive Organ Growth Sharing; U04 RGS Radial Growth Sharing; U05 pruning and regrowth |
| Environment | E01 NES Neighborhood Environment Sharing; E02 Organ Resource Transport Contract; E03 Forest Temporal Response Sharing |
| Observation | V01 VCTS View-Conditioned Tree Sharing; V02 DLFS Depth-Layer Foliage Sharing; subordinate V02-A finite-view approximate observation contract |

The [glossary](GLOSSARY.md) preserves stable method IDs and historical aliases. FOCS is a composition-contract layer, not a standalone compression algorithm. VCTS and DLFS select observed representations; they are not growth rules.

## 3. Evidence from the individual prototypes

The following are results for the stated finite specimens, inputs and conditions, not measurements of the integrated system.

| Study | Evidence |
|---|---|
| [Initial finite tree / STS, PCS, CGS](tsg-v1.0/README.ja.md) | Direct and DAG skeleton expansion, local edits, abstract budget checks. Symmetric artificial example: 16,383 occurrences and 51 reachable records. No general runtime advantage. |
| [Canopy / OCTS](tsg-canopy-foundation/NOTES.ja.md) | Four normalized broad/open mesh payloads recover the original SHA-256 values. Four Blender render comparisons total 2,683,200 identical pixels. Only the connectivity templates are shared; position and color remain individual. |
| [Underground roots / FOCS](tsg-root-foundation/NOTES.ja.md) | Two specimens, 22,245 organs, separate dictionaries with 28 templates versus 14 shared templates; six mesh hashes match. Selected raw arrays: 31,049,939 to 25,101,861 bytes, not entire files or VRAM. |
| [Neighborhood environment / NES](tsg-nes/NOTES.ja.md) | 5,000 allocation cases and 400 full versus incremental snapshot transitions. Three individuals' one-snapshot response geometry was rendered; mixed leaf cells fell from 87 to 23 and mixed root-tip cells from 11 to 4. Mixed-cell counts do not measure actual collisions. |
| [Progressive organ growth / POGS](tsg-growth-history/NOTES.ja.md) | 30,165 organs, 200 ticks and 147,534 growth grants compared with direct, incremental and independent Rust calculations. Nine mature meshes match originals. A Python state-only median of 1.994 to 0.224 s excludes the audit oracle from both paths and excludes assembly or drawing. |
| [Radial growth / RGS](tsg-final-candidate/radial/README.ja.md) | 5,944 woody/root organs, 151,968 ring measurements across three stages, 81/81 boundary rings match exactly, maximum internal socket discrepancy 0.862 µm; nine mature mesh payloads match. |
| [Resource transport / E02](tsg-final-candidate/transport/README.ja.md) | A three-node-per-tree abstract integer-token model with one-tick arrival delay and conservation checks. Independent references match 480 rows over two 80-tick scenarios and 3,600 rows of the longer 600-tick run. At small scale, caching was slower; direct computation is the default. |
| [Pruning and regrowth / U05](tsg-final-candidate/prune/README.ja.md) | Removed 100 woody organs and 600 leaves, generated 141 woody organs and 736 leaves with fresh IDs; retained geometry, color, sockets and the underground root payload match. Includes 1,200 invalid-operation rejections. |
| [Forest temporal response / E03](tsg-final-candidate/forest_dynamic/README.ja.md) | 32 times with shading, drought, tree removal and recovery; 1,280 organ responses and 329 added segments, independently checked. Includes 500 random field transitions. Reduced evaluation counts are not measured time reductions. |
| [VCTS / projected LOD and shared wind phase](tsg-vcts-leaf/NOTES.ja.md) | 9,521 leaves: 161,857 versus 19,042 triangles in the far view; foreground soft alpha IoU about 0.974. In a separate 16-tree far-view Godot Metal trial, direct median GPU times were 1.691–2.012 ms, adaptive 0.792–0.815 ms. Full frame times did not improve in the approximately 16.6 ms runs. |
| [DLFS / depth proxies](tsg-dlfs/NOTES.ja.md) and [finite-view approximation](tsg-dlfs/NOTES-APPROX.ja.md) | Under a fixed view, the split reference and RGBA proxy image files match exactly; 398 foreground pixels differ from the unsplit direct render. A depth proxy improves the intermediate-occluder counterexample, not arbitrary viewpoints. A calibrated trajectory accepts a proxy at 15 of 24 positions, reverting to direct at nine. Performance reversals and preparation costs remain. |

Individual and integrated results are separate evidence categories. Passing each component does not prove refinement of every possible composition. An integrated measurement must identify its actual combined model, execution path, scene and conditions.

**[Integrated lab and measured results](tsg-final-candidate/integration/README.md)**. Run `python3 reproduce-core.py` and `python3 reproduce-demo.py` in an expendable checkout; BLENDER/GODOT can designate executable paths.

## 4. Reproduction and evidence

Individual study folders document their inputs, implementation, reproduction commands, results and counterexamples. Prototype dependencies include Rust, Lean 4.19, Python 3, Blender 4.3.2 and Godot 4.8 on Mac; refer to each study for its specific requirements.

- Lean proves the finite propositions written in the respective files, not full formal correctness of the implementations or plant biology.
- Direct reference evaluations, independent oracles, reloaded saved mesh data, and actual rendered images are distinct checks.
- Regenerating the old Canopy from its seed did not bit-match the originally saved assets. Tests against those assets use the saved payload as the authoritative baseline; generator tests are separately scoped.
- Pixel equality is conditioned on the particular camera, illumination and renderer. Cross-GPU image-hash equality is not assumed.
- Check the original-input dependencies and whether they are included before rerunning any study. Full reproduction is not established for a study that needs an omitted input.

## 5. Related work

Bidirectional plant-environment models, self-organization, space competition, plant instancing, tree DAG compression, LOD and depth images all have substantial prior work. TSG is an experimental composition of explicit, finite contracts and implementations. It does not claim general superiority or establish academic novelty.

- [Visual Models of Plants Interacting with Their Environment (1996)](https://www.algorithmicbotany.org/papers/enviro.sig96.html)
- [Modeling Trees with a Space Colonization Algorithm (2007)](https://www.algorithmicbotany.org/papers/colonization.egwnp2007.html)
- [Self-organizing Tree Models for Image Synthesis (2009)](https://www.algorithmicbotany.org/papers/selforg.sig2009.html)
- [Realistic Modeling and Rendering of Plant Ecosystems (1998)](https://algorithmicbotany.org/papers/ecosys.sig98.html)
- [Tree self-nestedness / DAG research (2010)](https://algorithmicbotany.org/papers/selfnest.cbb2010.html)
- [Layered Depth Images (1998)](https://grail.cs.washington.edu/projects/ldi/)
- Official Godot [Mesh LOD](https://docs.godotengine.org/en/stable/tutorials/3d/mesh_lod.html) and [HLOD / visibility ranges](https://docs.godotengine.org/en/stable/tutorials/3d/visibility_ranges.html)
- Forestry and Forest Products Research Institute, historical research report 94, [camphor tree root excavation, Fig. 30, p. 100](https://www.ffpri.go.jp/labs/kanko/94-1.pdf#page=103) (qualitative shape reference, not an image/PDF redistribution or calibration source).

## 6. Limitations and license

This is finite game-oriented geometric research. Real plant growth, physiology, mechanics, material transport, calibrated time scales, species identification, collision-free geometry, arbitrary-view image equivalence, and general acceleration are not established. See [limitations](LIMITATIONS.md).

Version 1.0 is distributed under the [MIT License](LICENSE). The bundled procedural source, generated fixtures, and rendered examples are included; cited publications and external software remain subject to their respective rights and are not redistributed here.
