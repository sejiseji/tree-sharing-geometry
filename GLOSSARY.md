# Definitions and glossary / 定義・用語索引

## Stable method identifiers / 安定ID

TSG-C* = composition/structure（構造）, TSG-U* = updates（更新）, TSG-E* = environment（環境）, TSG-V* = observation（観測）. 以前の記録・コードと対応できるよう、略称は歴史的識別子として保存する。自然な日本語表示名・版の追記は構わないが、過去定義を黙って変更しない。新たな略称を付与していないE02・E03・U05について、既存担当資料の見出しを採用する。

| ID | Historical acronym / English | 日本語表示名 | Contract and scope / 成立条件と責務 |
|---|---|---|---|
| TSG-C01 | STS / Subtree Sharing | 部分樹形共有 | Exact interning of ordered finite subtree records; uniform local attributes and ordered child IDs. 順序付き局所レコードの厳密一致。 |
| TSG-C02 | OCTS / Organ Connectivity Template Sharing | 器官接続型共有 | Identical vertex count and ordered local face-index lists; other measured attributes retained per organ. 頂点数と順序付き局所面添字が同一の接続だけを共有。 |
| TSG-C03 | FOCS / Forest Organ Contract Sharing | 森林器官契約共有（器官別構成共有） | Composition and attachment contracts across trunk/branch/leaf/root; shared dictionary of exact connectivity templates. 器官間契約を満たす構成層。 |
| TSG-U01 | PCS / Path-Copy Sharing | 局所経路分離・再結合 | Transactional local occurrence-path update; unchanged records retained and candidate validated prior to commit. 経路上の祖先のみ再構成し、全候補検査・拒否・ロールバック。 |
| TSG-U02 | CGS / Conditional Growth Sharing | 条件付き成長共有 | Memoization under matching complete local attributes, assigned budget and signals. 有限整数成長規則、局所属性・割当・外部信号の一致。 |
| TSG-U03 | POGS / Progressive Organ Growth Sharing | 段階器官成長共有 | Prefix of an immutable guide; preceding-tick parent socket condition and finite cell grants; maturity restores original payload. 不変ガイドの整数接頭部・親の前時刻条件・有限資源枠。 |
| TSG-U04 | RGS / Radial Growth Sharing | 断面肥大共有 | Ring-centered scale with bounded integer coefficient, synchronized seam and taper, exact original at maturity. 同中心断面・整数係数・対応境界・時刻同期。 |
| TSG-U05 | Pruning and regrowth (research candidate; English display description) | 剪定・再成長（研究候補） | Remove target and descendants; retain untouched IDs and state; generate fresh IDs at valid sockets. 対象＋子孫除去、残存器官不変、新規ID。 |
| TSG-E01 | NES / Neighborhood Environment Sharing | 近隣環境契約 | Complete dependency keys for finite shared demands and supplies; pure proposal is separate from allocation. 近隣光列・土壌セルの完全な依存キー、配分保存。 |
| TSG-E02 | Organ Resource Transport Contract | 器官間資源輸送契約 | Separate integer token ledgers and one-tick transit in a three-node-per-individual abstraction. 物理量でない水・炭素トークン、1ティック遅延、独立収支。 |
| TSG-E03 | Forest Temporal Response Sharing | 森林経時応答共有 | Time-snapshot, bounded target changes, residual credit and append-only finite guides; updates support-dependent fields. 有限目標変化・残差・既成接頭列保持、支持の差分。 |
| TSG-V01 | VCTS / View-Conditioned Tree Sharing | 視点条件付き樹形共有（視点依存詳細度選択） | Conservative projected-size selection and hysteresis for tested perspective settings; immutable growth state. 葉の幾何投影上限と表現切替。 |
| TSG-V02 | DLFS / Depth-Layer Foliage Sharing | 深度層葉群共有（奥行き層による葉群代理描画） | Fixed observation, near geometry and rear color/optional depth proxy; direct fallback outside contract. 固定視点と遮蔽条件、奥行き層代理、契約外は直接法。 |
| TSG-V02-A | DLFS finite-view approximate contract | 許容誤差付きDLFS（有限視点契約） | Explicit pixel/temporal budgets on individually certified observation states; direct fallback. V02下位条件であって独立生育演算ではない。 |

The term “DLFS-D” in the depth experiment denotes the optional nearest-depth extension of DLFS; it is not an additional top-level operator. 「DLFS-D」は最近接深度付加方式の実験名。

## Concept boundaries / 概念境界

- **Organ / 器官**: finite modeled element such as a branch tube or leaf blade, not a biological tissue claim.
- **Occurrence / 出現**: an instance/path of a record; exact sharing of a record is distinct from object/world placement.
- **Socket / ソケット**: explicitly indexed attachment site, with separately checked geometry/attributes. Parent relations do not ensure a water-tight union.
- **Stable ID / 永続ID**: introduced in the pruning/regrowth study; old PCS occurrence paths and bank-local record IDs are not persistent IDs.
- **Exact payload / 厳密配列**: byte- or value-equal declared arrays under the study's normalization; no automatic guarantee for whole Blender files, GLB, all attributes, or render output.
- **Observation / 観測契約**: the view, rendering conditions, required outputs and relevant history. A view camera does not define shadows or reflections automatically.
- **Approximate representation / 近似表示**: accepted only against specified error/observation criteria; projected geometry bounds are not pixel-color or perceptual guarantees.
- **Growth / 成長**: deterministic finite growth ticks or guided-prefix updates, not elapsed biological years.
- **Water and carbon / 水・炭素**: abstract independent tokens in E02; no physical units or validated biological transport equations.
- **Dependency key / 依存キー**: all inputs that determine a pure result, including changed/removed support; shape similarity and distance alone are not enough.
- **Shared proposal / 提案共有**: memoization of a pure proposal function under identical keys. A global allocation or individual's history cannot be duplicated from that key alone.

## Versioning / 版管理

Keep the stable method ID and original term in all references. A redefinition must state the previous version, changed assumptions, compatibility/rollback semantics, and tests. Display aliases do not change an implementation contract. The initial v1.0 finite-tree prototype is historical evidence; later Canopy-based work is not silently substituted for its original artifacts.

## v1.1 research preview / 追加研究候補（v1.0外）

[Extended definition map](docs/media/v1-overview/05-definition-map-candidates-en.png) / [日本語の統合定義](research-v1.1-canopy/TSG-Definitions-2026-12-30.ja.md)

| Candidate ID | English / 日本語 | Scope |
|---|---|---|
| TSG-U06 | Foliage Density Layout / 葉群粗密配置 | Authored layout with fixed tips and preserved record count / 造形側の候補 |
| TSG-V01-B | Four-stage observation contract / 四段階観測契約 | V01 selection policy, integrated switching not implemented / V01選択方針 |
| TSG-V03 | PCGS / Porous Crown Group Sharing / 透過樹冠群共有 | Local crown proxy and representative leaves / 観測側の候補 |
| TSG-V03-A | Opaque/cutout patch partition / 不透明・透過パッチ分割 | V03 submode; proxy coverage is not an arbitrary-view certificate / V03下位方式 |

These are research candidates outside the v1.0 tag; the stable IDs and original contracts of v1.0 remain unchanged.


## v1.2 research / 四段階観測の有限実証
[TSG-V01-B / Four-stage observation contract](research-v1.2-observation/README.ja.md) selects L0–L3 from exact, individually measured finite-view certificates with direct fallback, stable wind clock and safe dwell. It is an implementation of the v1.1 design candidate for the tested finite route only, not an arbitrary-view guarantee or a change to V01's original contract. L3 uses approximate area-compensated sparse foliage.


## v1.3 research / 複素位相因子共有
[TSG-V04 / CPFS — Complex Phase Factor Sharing](research-v1.3-complex-phase/README.ja.md): share a common temporal factor for the same frequency and clock, retaining per-group spatial phase and state. Fixed-axis complex composition only; distinct 3D axes need separate treatment. CPU scalar trial improved, GPU texture trial is not a default replacement. Changes to shader/phase inputs invalidate existing observation certificates.

## v1.4 research / 葉群粗密配置の環境適応
[TSG-U06-E](research-v1.4-environment/README.ja.md): finite Base/Auth group choices using declared proxy cost, strict descent and complete changed/removed supports; geometry is retained except admitted local positions. 有限代理費用・厳密減少・旧新支持を用いる離散選択。生物的生育や全体最適ではない。

## v1.5 research / 連続視点支持予算契約
[TSG-V01-C (CVSB, candidate)](research-v1.5-continuous-view/README.ja.md): conservative projected supports for bounded camera cells and union budgets; primary local opaque/cutout profile only, invalidation on changed geometry and view, direct fallback. 有界カメラセルの保守支持、複数木の画素集合合併、契約外は直接法。

## v1.6 research / 生育・環境フィードバック連成
[TSG-E04（研究候補） / Coupled growth and environmental feedback](research-v1.6-coupled-growth/README.ja.md): feedback of current root/leaf demands into E02 role-level resource transport, paid prefix/radial growth and generation-separated pruning/regrowth; stage-specific, fixed-observation rendering with direct fallback. 役割単位の抽象輸送、実段階需要、別払い肥大、新ID、固定観測の契約。既存E01/E02/U03/U04/U05を接続した有限候補。

## v1.7 research / 動的器官森林共有
[TSG-E05 / DOFS — Dynamic Organ Forest Sharing](research-v1.7-forest-growth/README.ja.md): finite growing organ graph with unique IDs, per-organ delayed resource transfers, direction selection from frozen environment, incremental spatial support updates, prune loss and reserved regrowth capacity. 新規器官を局所環境に応じて生成する有限モデル。固定成長ガイドと区別し、既存のE01–E04を変更しない。

## v1.8 Dynamic Observation Support Contract (DOSC) / 動的観測支持契約（DOSC）

TSG-V01-D / DOSC: stable organ IDs, exact leaf payload identity, old and new supports, bounded camera cells and four leaf levels with a union budget. [Research evidence](research-v1.8-dynamic-observation/README.md) / [日本語](research-v1.8-dynamic-observation/README.ja.md)。

## v1.9 Resource-Adaptive Rendering Selection (RARS) / 資源適応型描画選択（RARS）

TSG-V05 / RARS: measured setup/render costs, predicted camera-cell transitions, logical memory preferences and error-gated selection; per-tree mesh identity and shared wind/season uniforms. V05 avoids conflict with V04 (CPFS). [Research evidence](research-v1.9-adaptive-forest/README.md) / [日本語](research-v1.9-adaptive-forest/README.ja.md)。

## TCSS v0.1 Tree Color State Sharing / 樹形色状態共有
C01 color-state separation, C02 response equivalence over all legal states, C03 support-local updates. A fixed-geometry TSG×ATG extension, not a replacement for shaders. [Research](research-tcss-v0.1/README.md) / [日本語](research-tcss-v0.1/README.ja.md)。


## Group extension and common growth clock / 群拡張・全木共通成長時計（研究）

[Research overview](research-g01-g06-whole-growth/README.md) / [日本語](research-g01-g06-whole-growth/README.ja.md)

- TSG-G01 GOS: geometric SO(3)/SE(3) orbit sharing, not individual growth-state equivalence.
- TSG-G02: stochastic direction selection; historical cut-port reuse is superseded by G03.
- TSG-G03: closed wound exclusion and eligible surviving nearby bud.
- TSG-G04: discrete generations, prior parent maturity.
- TSG-G05: concurrent regrowth and retained-crown growth under one EASY resource pool.
- Common whole-tree growth clock: proposed cross-contract revision; direct/cache toy checks, not full integration.
- TSG-G06: bounded thirty-generation parent–child growth on three distinct forms; 30 refers to actual lineage depth, not years; no general biological calibration.

- TSG-G07: frozen proposals, joint resource/slot resolution, common radial growth and conditional recurrent pruning. [Definition](research-g07-frozen-growth/README.md) / [日本語](research-g07-frozen-growth/README.ja.md).

- TSG-G08: embedded centre attachments and moving surface-vertex anchors on source 3D trees. [Research](research-g08-real-anchors/README.md) / [日本語](research-g08-real-anchors/README.ja.md).
