# Complex Phase Factor Sharing (CPFS / TSG-V04) — v1.3 research

[![Actual matched-phase camphor and cedar: direct shader vs complex phase](media/phase-en.gif)](https://sejiseji.github.io/tree-sharing-geometry/index.en.html#complex-phase)

**CPU scalar wind evaluation improved; the GPU texture prototype is not adopted by default.** [日本語の詳細定義](README.ja.md) · [CPU evidence](evidence/phase-results.json) · [GPU evidence](evidence/gpu-verification.json)

A fixed-axis 3D rotation can be represented by an axial coordinate h and a complex planar coordinate z. For unit complex q, (h,z) → (h,qz). Composition, norm preservation and inverse follow from standard complex algebra. Rotations about different axes do not commute; one complex factor does not encode arbitrary 3D rotation.

For the existing group wind channels, s_g(t)=sin(ωt+φ_g)=Im[exp(iωt)exp(iφ_g)]. Share only the temporal complex factor for the identical frequency and clock; retain each group phase, world placement, amplitude and growth state. Changed phase inputs, world transform, or clock invalidate the cached representation. V04 is an observation-side motion candidate, not a growth or plant-physics law; the algebra is standard, not a novelty claim.

| Copies of 268 actual group centers | Scalars per tick | Direct median (ms) | Shared median (ms) |
|---:|---:|---:|---:|
| 1 | 536 | 1.253 | .318 |
| 16 | 8,576 | 12.546 | 2.637 |
| 64 | 34,304 | 41.923 | 7.837 |
| 256 | 137,216 | 166.200 | 31.203 |

Swift optimized CPU evaluation of two channels for 240 ticks, including output and checksum on both paths; setup at 256 copies about 1.01 ms. 43,351,680 scalar comparisons, max short-time difference 7.28e−15. Independent Python: 891,904 phase comparisons up to |t|=86,400s (specified phase window 4,096 rad), max difference 1.455e−11; 10,000 exact rational fixed-axis rotation checks. Lean 13 abstract theorems over integer complex arithmetic and rational-unit numerator identities, including the distinct-axis counterexample. No general floating-point theorem. At t=10¹² and 10¹⁶ seconds, direct and shared double evaluations diverge by ~1.22e−4 and ~1.68, respectively. Out-of-window, stale and invalid inputs must not silently reuse cached phases.

The Godot shader prototype replaces the group-center UV2 coordinates with group indexes and caches four scalar phase components per group/instance in RGBA32F. Full mesh coordinates/indices are preserved. The test uses fixed identity basis, fixed positions and bounded clock. Translation, rotation and out-of-window time each fell back to direct with identical PNGs for both specimens. Changed shader invalidates v1.2 image certificates; no automatic adoption.

| 16 trees at 65m, Godot 4.8 Mobile Metal on M4 Pro | Direct GPU median range (ms) | Complex GPU median range (ms) |
|---|---:|---:|
| Cedar | 5.72–5.77 | 6.97–9.88 |
| Camphor | 2.26–3.08 | 2.54–2.60 |

80 image pairs: 4,775 of 41,472,000 pixels changed, 23 differed by >20, maximum component difference 181/255, max image mean component delta .000327 in 8-bit units. Tiny mean difference is not exact or perceptual equality. Cedar slowed down; camphor did not show stable benefit in fresh testing. Frame time remained ~16.6ms; no FPS or general GPU gain. Mesh conversion ~316/65ms, atlas setup ~1.3ms for 16 trees. Atlas payload 17,152/14,336 bytes is not full VRAM. Keep direct shader as default.

Fresh reproduction matched all 172 PNG hashes, group CSV and independent numeric report. Use the v1.1 regenerated assets, Swift, Python, optional Godot/Blender GPU test and Lean 4.19:
```sh
python3 reproduce.py --assets /path/to/v1.1-generated --work /path/to/new-work --gpu
lean lean/ComplexPhase.lean
```
Omit --gpu for CPU only. Full evidence and counterexamples included; the GIF is cropped actual Godot footage. MIT, prior fixed tags unchanged.
