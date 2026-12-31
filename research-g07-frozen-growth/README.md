# TSG-G07 research — Frozen proposals, joint resolution, recurrent pruning

Published finite research example. This is a **synthetic integer-slot model**, not a botanical model or the BranchGarden game. It integrates the previous whole-tree clock, near-bud/wound separation, stage-gated growth, radial support, shared resources and repeated pruning.

Every tick freezes the surviving tree after boundary pruning, enumerates longitudinal/radial and birth proposals, binds a deterministic random draw to each stable bud/tick key, jointly reserves both water/carbon and abstract spatial cells, then commits only granted operations. Stable priority is waiting time, event kind, and ID. Existing and new organs follow the same stage classifier. Parent surface anchors are propagated exactly in a 2D orthogonal integer geometry. Dead IDs are never recycled, although a cut releases live-count capacity. Wounds do not create buds. The stage cache shares only a pure local classifier; the resource resolver and draws remain authoritative.

Results: 3 distinct synthetic forms × 2 resource regimes × 2 first-cut timings × 24 ticks. All 288 tick histories agree exactly between direct, cached and reverse-enumeration variants. In all six EASY trials, the new near-bud branch becomes cuttable at tick 9 or 13, and another nearby bud is born at tick 11 or 15. Finite budgets (3 water, 4 carbon per tick) do not reach the new-branch cutting threshold within 24 ticks. Initial surviving branches grow too. No-bud, thin-parent and capacity-release cases illustrate conditional rather than universal closure.

A distinct ordered-reservation example shows enumeration dependence; the stable resolver removes that dependence under its explicit rule, not by asserting equivalence with the previous game implementation. Independent replay: 360 ticks, 1,636 proposals, 965 paid grants, 126 births, 2,869 attachments, 21 cuts; all pass. Lean 4.19 checks 14 finite arithmetic/attachment lemmas and 5 concrete examples, not a proof of Python refinement or real plant behaviour.

![Actual finite integer geometry, same scale](comparison.png)

Run `python3 model.py`, `python3 verify.py`; optional `lean G07.lean`; macOS `swift render.swift`. See [Japanese detailed definition](README.ja.md). The BranchGarden game and the earlier fixed research releases are unchanged.
