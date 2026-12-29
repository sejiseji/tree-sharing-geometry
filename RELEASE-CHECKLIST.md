# Release candidate checklist / 公開前確認

This checklist describes remaining release checks. It is not a claim that an item has been completed. / 公開時に実際の配布コピーで照合する項目。未確認項目の合格を主張しない。

## Content, source and rights
- [ ] Confirm the user's chosen license and rightsholder attribution. MIT may be considered but must not be silently assigned. Add the confirmed LICENSE and update the final README license wording.
- [ ] Verify all source code, generated models, rendered images, third-party dependencies and fonts for redistributability; include required notices. Source references are citations, not redistribution permission.
- [ ] Exclude external research PDF/scans, private game scenes/assets unrelated to this research, proprietary data, secrets, authentication material, personal paths or logs.
- [ ] Only include an old saved Canopy mesh if its rights and necessary materials are clear. Distinguish a saved authoritative reference from a regenerated asset. The user's game's private repository itself must not be copied wholesale.
- [ ] Distinguish original geometric fixtures from published source measurements: the camphor root excavation figure is a qualitative reference, not a quantitative calibration or included source asset.

## Structure, naming and scope
- [ ] Ensure all stable IDs in GLOSSARY.md correspond to the retained chapter and implementation; retain historical names and aliases, especially the initial v1.0.
- [ ] Place README.md, README.ja.md, GLOSSARY.md, LIMITATIONS.md and this checklist at the public research root. Relative links assume original study-directory names and tsg-final-candidate/{radial,transport,prune,forest_dynamic,integration} beneath that root; update links to the actual distribution tree if layout changes, and check every link.
- [ ] Distinguish base, conditional extension, separate trials and later combined execution. Do not sum theorem/test counts from different studies and present them as one integrated verification.
- [ ] Verify the documented English/Japanese summaries and numeric results against the final evidence; document missing fixtures and conditional reproducibility rather than claiming all tests run.
- [ ] Keep old unconvincing meshes and negative findings documented as research history where redistributable; never imply that a correct finite definition guarantees an attractive tree.

## Reproduction and artifact integrity
- [ ] Select exact public inputs, scripts, output schemas, test fixtures, and instructions. Do not include build caches, `target/`, `__pycache__/`, unneeded raw high-volume temporary frames or stale generated artifacts.
- [ ] Test the actual public copy in a clean workspace, including positive, negative, abnormal-input, and direct-reference comparisons. Record tested tool versions and per-study results. Runs requiring private/omitted inputs are explicitly not clean-reproduced.
- [ ] For integration, run the actual combined entry point and record its stage/action coverage, independently evaluated invariants, renderer, OS/device, quantitative output and any failures separately from individual results.
- [ ] Record SHA-256 manifests of intended release files (including source and evidence) and verify after staging and after anonymous retrieval. Do not treat matching selected array hashes as entire model/file equivalence.
- [ ] Recheck photos/render captures visually; label diagnostic skeletons, finite proxies, approximate images and time/state differences. Do not pass diagnostic images off as final natural art or real field data.

## Claims
- [ ] Preserve qualifications: finite game scene; unvalidated biological/physical models; no scientific novelty or general performance claim. Cite the prior-art links in both readmes.
- [ ] For timing, state hardware, renderer, scene, observation, warmup, repeat count, time scope, cache preparation/reuse and observed adverse conditions. Do not compare GPU-only time to preparation wall time to derive a break-even point.
- [ ] For visual comparisons, report view, lighting, foreground/whole-image scope, and relevant metric. For DLFS, fixed/finite calibrated views and direct fallback only; no arbitrary-view warranty.
- [ ] Include release status and exact version only after the maintainer has chosen and verified it. Release checklist and any uncompleted items must remain transparent.
