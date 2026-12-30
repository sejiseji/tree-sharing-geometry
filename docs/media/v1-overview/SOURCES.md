# TSG v1.0 explanatory figure set / 解説画像

These are composed explanatory figures, not original scientific figures. Actual render panels come from the TSG v1.0 repository (MIT; tag `v1.0`). The diagrams are newly drawn for explanation. They do not reuse third-party research illustrations or depict measured botanical data. / 実描画パネルは公開済みTSG v1.0の生成物のみ。概念図は説明用に新規作図。先行論文の図版や実植物の測定データは転載していない。

## Files

- `01-structure-{ja,en}.png`: structure/organ composition; actual Canopy cutaway plus schematic local connectivity. / 幹枝葉根・接続型と個体差。
- `02-environment-growth-{ja,en}.png`: environmental response, common update sequence, guided growth and pruning/regrowth; distinct finite modeling trials across rows. / 近隣環境応答・段階成長・剪定再成長。各行は別実験。
- `03-observation-{ja,en}.png`: VCTS rendered LOD pairs and triangle counts; DLFS cross-section schematic and fallback conditions. Each original/selected pair uses equal magnification, but rows differ in scale. / 視点LOD・奥行き代理。
- `04-definition-map-{ja,en}.png`: released v1.0 only, all 14 stable method identifiers grouped into four families. / 公開済みv1.0だけの定義系統図。
- `05-definition-map-candidates-{ja,en}.png`: separate architecture map with clearly dashed additional research candidate section; U06 is layout, V01-B is V01's selection policy, V03 is observation and V03-A is V03's subordinate method. Not presented as part of v1.0. / 追加候補は点線で隔離。v1.0本文への画像としては04を優先し、追加候補の公開時に05を使用する。

## Sources relative to the released repository root

- `README.ja.md`, `README.md`, `GLOSSARY.md` and `LIMITATIONS.md` — public model, stable IDs and scope.
- 01: `tsg-root-foundation/results-v2/render-shared/full-front.png` (actual render). The 22,245 organs, 28 → 14 templates, six recovered mesh hashes and the 1.712 m socket mismatch counterexample are documented in `tsg-root-foundation/NOTES.ja.md`.
- 02 environment: `tsg-nes/results/grove-baseline/grove-front.png`, `tsg-nes/results/grove-responsive/grove-front.png`; `tsg-nes/NOTES.ja.md` records 87 → 23 mixed leaf cells in the 1 m grid. The comparison is one-snapshot response, not temporal or biological growth.
- 02 growth: `tsg-growth-history/results/growth-36.png`, `growth-72.png`, `growth-200.png` in the same directory; `tsg-growth-history/NOTES.ja.md` records guided prefix stages and mature hashes. These images are not the later integrated dry scenario.
- 02 prune: `tsg-final-candidate/prune/before.png`, `pruned.png`, `regrown.png` in the same directory; `tsg-final-candidate/prune/README.ja.md` documents retained and fresh IDs.
- 03: `tsg-vcts-leaf/results-v2/lod-comparison.png`, `tsg-vcts-leaf/NOTES.ja.md`. The geometric far representation retains 19,042 leaf triangles and a 350 m view narrowed from 45° to 5° restores the near representation; exact metrics are specific to the listed trial. DLFS schematic is drawn from the published conditions in `tsg-dlfs/NOTES.ja.md` and `tsg-dlfs/NOTES-APPROX.ja.md`.
- 04: `README.ja.md`, `GLOSSARY.md` (newly drawn architecture).
- 05: additionally the separate next-research definition document `TSG-Definitions-2026-12-30.ja.md`; not part of the released v1.0 tag at creation. No render from that candidate document is included.

## Regeneration

Requires macOS AppKit and Swift. Save the script and source images under their listed paths.

```sh
swift generate.swift /path/to/tree-sharing-geometry /path/to/output
```

Fixed-width 1200px PNG. Normally display the corresponding language version at the README width; the source is legible at full size. Source-render panels use aspect-preserving fit; the LOD montage retains the source comparison's intentionally enlarged views. Labels and arrows are added locally by the script.

Recommended README insertion (if copied to `docs/media/v1-overview/`):

```md
![樹形共有幾何：器官構造と共有の概念図](docs/media/v1-overview/01-structure-ja.png)
![環境・段階成長・剪定の個別試作](docs/media/v1-overview/02-environment-growth-ja.png)
![視点LODと奥行き代理](docs/media/v1-overview/03-observation-ja.png)
![TSG v1.0の定義系統](docs/media/v1-overview/04-definition-map-ja.png)
```

Use the corresponding `-en.png` filenames and translated alt descriptions for English README. Do not silently append the 05 candidate map to the v1.0-only scope; label the candidate section explicitly.
