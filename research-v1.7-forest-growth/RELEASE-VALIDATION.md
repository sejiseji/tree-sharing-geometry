# v1.7 release verification / 公開検証

- Original research candidate archive SHA-256: `d01e59e16d88c213cf4d60832f4cc21f7c00336ec9666023202cdba6a706cd86`. Its manifest was checked before publication preparation.
- All four large state JSON files are now gzip-compressed; the five original data hashes (including independent verification JSON) are recorded in [EVIDENCE.sha256](results/EVIDENCE.sha256).
- A new working directory was populated from the public candidate. Evidence unpacked and matched, independent Python replay and Lean 4.19.0 passed, direct and shared calculations regenerated the normal/stress and 24/48-tree scenarios. All five original state/evidence hashes matched again. [Public-copy validation output](results/public-check.log).
- The first 48-tree audit-inclusive timing was 12.99 → 11.68 s; public-copy rerun was 12.42 → 11.23 s. Timings are specific measurements, not a general claim.
- [Original render audit](results/render-scale-48.json), [repeat-pruning render audit](results/render-focus-5-6-stress.json), and [independent replay results](results/verification.json) retain the underlying figures. English comparison and looping 11-frame GIF were generated from the actual Blender renders.
- 日英資料を整え、既存v1.0〜v1.6固定タグを保持。同一の有限整数モデルについての検証であり、連続形状・植物生理・任意のゲーム性能の保証ではない。

License: [MIT](../LICENSE).
