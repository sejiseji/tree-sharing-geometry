# Individual tree environment and growth recheck

Three distinct individuals from one broadleaf generator, not scaled copies. Branch counts and angles, near-base trunk diameter (ring 5, not DBH), leaf counts and root spread/depth vary. 25,628 organs share 14 local connectivity types (42 in separate dictionaries). Positions, sockets, material indices and smoothing remain individual; nine reconstructed mesh hashes matched independently reopened inputs.

![Individual trees](../docs/media/individual-environment/individual-comparison-en.jpg)

![Structure and roots](../docs/media/individual-environment/individual-structure-en.jpg)

## NES neighborhood response

![Environment response](../docs/media/individual-environment/environment-en.jpg)

The existing E01 rules adjust branch direction/length, leaf density, trunk radius/tilt and root directions from one shared snapshot. Mixed 1 m leaf cells 35→9; mixed root terminal cells 17→10. 200 random thinning controls at matching leaf counts gave 33–35 mixed leaf cells. Exact rational allocations and incremental/direct equality checked (90/158 light columns, 70/96 soil cells changed). 27 exact external root rings and 1,451 internal sockets checked. Mixed cells are proxy counts, not collisions or physical illumination. Total light allocations can decrease.

## POGS growth under drought

![Growth comparison](../docs/media/individual-environment/growth-en.jpg)

The responsive trees are fixed mature guides for U03. Central soil cells have zero allowance during ticks 12–43; normal/dry maturity is 117/145 ticks. At tick 52 middle-tree root stages are 2,945 normal, 447 dry. Crown/root allowances are independent, so crown histories are identical. 25,151 organs and 122,993 ordered grants matched direct, incremental and independent Rust replay; nine mature meshes match input hashes. Audit-inclusive Python direct 1.40 s, incremental 2.25 s. No general speedup, plant physiology or physical growth-time claim.

## Reproduction

Supplemental example, existing definitions and release tags unchanged. [Recorded measurements](evidence/). Fresh checkout: `BLENDER=/path/to/blender python3 research-individual-environment/reproduce.py`. Blender 4.3.2, Python 3, optional Rust and macOS Swift figure composition. Cross-GPU pixel bit equality is not claimed. [Archived v1.0 figure sources](../docs/media/v1-overview/SOURCES.md).
