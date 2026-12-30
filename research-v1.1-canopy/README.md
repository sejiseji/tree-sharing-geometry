# Tree Sharing Geometry: canopy density layout and view-conditioned LOD
TSG v1.1 research preview

**[Visual guide and comparison video (GitHub Pages)](https://sejiseji.github.io/tree-sharing-geometry/index.en.html)**: watch the 13.5 s actual Godot comparison first (Japanese, English or caption-free), then read the definition map, four-species evidence and reproduction links.

[日本語](README.ja.md) | [Consolidated definitions (Japanese)](TSG-Definitions-2026-12-30.ja.md) | [Detailed experiment notes (Japanese)](NOTES.ja.md) | [v1.0](../README.md)

This extension explores authoring foliage density before simplification, rather than merely simplifying a fixed tree. It retains individual organ identity, woody structures, leaf shapes and selected branch-tip geometry; representation selection is conditioned on observation and species. This is a finite game-geometry study, not a calibrated biological model, a claim of general speedup, or a claim of academic novelty.

![Extended definition map](../docs/media/v1-overview/05-definition-map-candidates-en.png)

## Candidate extensions
- **U06 Foliage Density Layout:** adjust permitted attachment positions while retaining the number, shape, identity and fixed tips of leaf records/sprigs.
- **V03 Porous Crown Group Sharing (PCGS):** local crown proxies plus representative outer leaves.
- **V03-A Opaque/cutout patch partition:** classify proxy UV patches into opaque, cutout or omitted; UV coverage is not a guarantee of real occlusion under arbitrary views.
- **V01-B Four-stage observation contract (design):** close detail, near leaf-level LOD, intermediate mixed crown, further simplification at distance; selection should use projected size, visual budgets, time/phase and measured costs. Four-stage online switching has not been implemented.

## Actual render comparison

Rows: camphor, Japanese black pine, ginkgo, Japanese cedar. Columns: ordinary full geometry, density-authored full geometry, density-authored leaf LOD, density-authored opaque/cutout proxy. Actual Godot images at 28 m, 720×720; enlarged for inspection. The new pine, ginkgo and cedar are illustrative game models, not measured specimens.

![Actual four-species renders](media/extension/01-species-en.png)

![Four-stage design and implementation scope](media/extension/02-stages-en.png)

![Cedar measurement and failure cases](media/extension/03-evidence-en.png)

[Raw render comparison](media/raw-comparison-four.png)

[Comparison video (13.5 s, English with measured values)](media/video/TSG-canopy-comparison-en.mp4) / [Japanese](media/video/TSG-canopy-comparison-ja.mp4) / [Caption-free](media/video/TSG-canopy-comparison-clean.mp4)

[Matched wind comparison (MP4, 2 seconds, silent)](media/matched-wind-2s.mp4). Left is density-authored full geometry and right is the mixed proxy. It does not demonstrate online LOD switching.

## Measurements
23,838 leaf/needle-tuft/sprig records, 4,102 fixed tips; 576 static renders, 800 matched motion renders and 240 GPU benchmark runs. Recorded comparisons use a fixed background, light, camera and wind phase between paired representations.

At 65 m, leaf-mask IoU averages 3 views × 2 phases. Godot 4.8 Mobile Metal, M4 Pro, 720×720, 16 overlapping trees, shadows off; GPU time is the range of medians from two repetitions. Leaf triangle counts exclude the woody mesh.

| Species | leaf LOD → mixed triangles | GPU milliseconds | leaf IoU |
|---|---:|---:|---:|
| Camphor | 19,042 → 13,150 | 1.37–1.46 → 1.34–1.35 | .921 → .789 |
| Pine | 78,400 → 26,032 | 1.45–2.27 → .83–.86 | .697 → .479 |
| Ginkgo | 61,300 → 27,761 | .89–1.03 → .79 | .966 → .751 |
| Cedar | 144,872 → 63,455 | 2.22–2.36 → 1.29 | .902 → .885 |

Cedar is the most promising observed case (56% fewer leaf triangles). Camphor shows visibly chunky crowns/filled gaps, pine loses needles, and ginkgo loses the fan-leaf detail. No candidate entirely opaque inner core passed the chosen cost/projection gate. Density authoring did not universally increase opaque UV coverage. We therefore retain ordinary leaf LOD wherever the visual contract fails. Whole-frame FPS, arbitrary camera behavior, dynamic switching and other devices remain unverified.

## Reproduction
Python 3, Blender 4.3.2 (bundled NumPy), and Godot 4.8 with a rendering device/window for optional native rendering. Inputs are frozen gzip snapshots with SHA-256 checks. Generated GLBs are not committed; recreate them with:

```sh
python3 reproduce.py --work /path/to/new-output
python3 reproduce.py --work /path/to/new-cedar-output --species cedar
python3 reproduce.py --work /path/to/new-render-output --render
```

Set BLENDER/GODOT to the executable paths if needed. Use new output directories; existing work is never overwritten. The script verifies frozen input hashes and key geometry/patch counts. A different Blender/GPU may not reproduce byte-identical GLBs, pixel values or GPU timings.

- `models/`: frozen inputs and digest manifest.
- `generators/`: original authoring source, reference links, and own renders.
- `evidence/`: recorded GPU and image audit JSON and a subset of raw matched renders; the full sequence is generated using the render option.
- `game/`: native comparison runner source.

Figure and video reproduction: [figures](media/extension/README.md) and [video](media/video/README.ja.md).

Original study software, models and generated media are MIT-licensed as specified by the repository. Linked external material and tools retain their respective terms. The v1.0 pinned release is unchanged.

The unpublished status in the dated experimental notes reflects their original preparation date. This research preview shares the artifacts; not-yet-implemented concepts remain explicitly marked.
