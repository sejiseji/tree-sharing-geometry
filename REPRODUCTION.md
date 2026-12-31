# Reproduction / 再現方法

This candidate preserves the study directory layout, source, finite inputs, and selected original results. Use a **disposable copy** because the reproduction scripts overwrite generated files. The numerical verification uses Python 3.14, Rust/Cargo 1.101, and Lean 4.19.0; Blender 4.3.2 and Godot 4.8 (Metal Forward Mobile) were used for the integrated demo on arm64 macOS (M4 Pro).

## Core numerical checks

```sh
python3 reproduce-core.py
```

Rust crates have no external dependency download requirement. The script checks seven crates in debug and release (48 named unit tests per build, plus repeats in chapter-level checks), all 14 Lean files (116 named theorem/lemma statements), independently decodes nine organ-array fixtures, checks NES allocations, growth grants, finite depth-layer cases, transport, and the coupled history. Lean proves finite statements; the model, Rust code and renderer are not claimed to be fully formally verified.

## Native demo

Put Blender and Godot in PATH, or set `BLENDER` and `GODOT` to their executable paths.

```sh
python3 reproduce-demo.py --test
```

Without `--test`, the script generates GLBs only; open `tsg-final-candidate/integration/game/project.godot` in Godot to interact. The bundled saved meshes and the regenerated radial/pruning/coupled geometry are enough for the lab. Meshes are generated rather than committed as large duplicate GLBs. The demo includes no source game, audio or external content. The same input state/triangles/diagnostic counts are checked across native repeats; video frames need not match byte-for-byte (wind clock and renderer timing).

## Historical experiments

Individual README/NOTES describe the inputs, command sequence and limitations. The preserved Blender originals and saved NES models are the authoritative fixtures; generating new meshes from the seed is not a guarantee of exact equality to those stored references. Older visual comparisons are preserved as evidence; the top-level commands do not regenerate every historical render. DLFS raw RGB files are in each matching `results-approx*/raw.zip`; extract in that directory before running the chapter's NumPy analysis. These optional high-volume analyses are not required by the core or demo script.

The repository copies exclude third-party papers, private game assets unrelated to this research, build caches, original logs, and large generated GLBs. The 16 saved Blender files were reopened and checked for linked images/libraries/audio/text blocks; personal home-directory metadata was replaced without changing geometry arrays, and 73 PNG outputs had only private-path text chunks removed. Older audit references to whole-file SHA-256 values are historical source values, not necessarily hashes of redacted copies. No image pixel content was changed by this metadata redaction.

## 日本語

`reproduce-core.py` は有限モデルの数値再現、`reproduce-demo.py --test` はBlenderの保存原本から統合Godot検証台を生成して実描画します。旧試作のすべてのレンダーを再生成する手順ではありません。計算の一致と画面のピクセル一致、観測時間と全フレーム時間を分けて読みます。別OS・異なるGPUの再現性は未確認です。

配布用コピーはMITライセンスです。公開後の匿名取得とマニフェスト照合は別途実施します。

## v1.7 forest growth
[Reproduction and finite model](research-v1.7-forest-growth/README.md) / [日本語](research-v1.7-forest-growth/README.ja.md). In a separate working copy, `python3 unpack-evidence.py` restores compressed audit JSON files with SHA-256 checks. `python3 forest.py`, `python3 verify.py`, `python3 scale.py`, `lean Forest.lean` reproduce numerical validation; Blender and the optional macOS Swift figure tools recreate visual evidence. No Godot integration required or claimed for v1.7.

## v1.8 Dynamic Observation Support Contract (DOSC) / 動的観測支持契約（DOSC）

Run Lean Dynamic.lean and Python verify.py stress scale-48 against the compressed reports and recorded native PNGs. [Research evidence](research-v1.8-dynamic-observation/README.md) / [日本語](research-v1.8-dynamic-observation/README.ja.md)。

## v1.9 Resource-Adaptive Rendering Selection (RARS) / 資源適応型描画選択（RARS）

Run Lean Adaptive.lean, Python numeric.py and Python verify.py results final wide short. Unpack calibration JSON in a disposable copy before native replay. Timing varies. [Research evidence](research-v1.9-adaptive-forest/README.md) / [日本語](research-v1.9-adaptive-forest/README.ja.md)。

## TCSS v0.1 Tree Color State Sharing / 樹形色状態共有
Run `sh reproduce.sh` from `research-tcss-v0.1` with Python 3, Rust and Lean 4.19.0; optional Godot 4.8 Metal render. [Research and detailed instructions](research-tcss-v0.1/README.md) / [日本語](research-tcss-v0.1/README.ja.md)。

## G07 frozen growth / 凍結提案・共同解決・反復剪定
In a separate working copy of [research-g07-frozen-growth](research-g07-frozen-growth/README.md), run `python3 model.py`, `python3 verify.py`, optionally `lean G07.lean` (Lean 4.19) and `swift render.swift` (macOS AppKit). [日本語](research-g07-frozen-growth/README.ja.md).

## G08 real anchors
Run model.py, verify.py, Lean G08.lean, Blender render.py, Panels.swift and Video.swift in an isolated copy. [日本語](research-g08-real-anchors/README.ja.md) / [English](research-g08-real-anchors/README.md).
