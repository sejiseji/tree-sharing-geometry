# 樹形共有幾何（Tree Sharing Geometry; TSG）

**幹・枝・葉・根を共有できる構造と個体ごとの生育に分け、視点に応じた描画を選ぶゲーム・映像向けの研究です。**

[![3個体・30世代の実描画ループ](docs/media/whole-growth/long-growth-preview.gif)](https://sejiseji.github.io/tree-sharing-geometry/#whole-growth)

**群拡張・剪定・全木共通成長時計（研究版）** — 3個体の25,628器官、23,125切断位置、4世代の再成長、残存樹冠と剪定系譜の同時生育を段階的に実証。G05では残存10主枝を含む85新枝、680成長許可を独立照合。G06では3個体の剪定・残存系譜を30世代まで追跡。実植物の較正・全体系の統合は未実施。 [動画・結果](https://sejiseji.github.io/tree-sharing-geometry/#whole-growth) · [定義と再現](research-g01-g06-whole-growth/README.ja.md)

<!-- research-presentation-summary -->

## 研究の要点

**樹形の共通構造と、個体固有の成長・観測を分ける。**

| 確認したこと・限界 | 内容 |
|---|---|
| 証左・条件 | G06：異なる3個体を30世代、1,100接続で独立照合。G08：12条件・288時刻で直接・共有・逆列挙が一致。 [固定版の証左](https://github.com/sejiseji/tree-sharing-geometry/blob/820120cb2aef08ea74d9b82c4fb5f1da61813a18/research-g08-real-anchors/README.ja.md) |
| 適用限界 | 有限モデルの検証。実植物の成長率・生理、連続3D衝突、一般的な速度向上は未保証。 |

[![共有計算の概念図](docs/presentation/overview-ja.svg)](https://sejiseji.github.io/tree-sharing-geometry/index.html#research-model)

*概念図：共有する規則と個体の状態を分離する。G06・G08は別々の有限検証である。*

[図と動画を読む](https://sejiseji.github.io/tree-sharing-geometry/index.html#whole-growth) · [検証と限界](https://sejiseji.github.io/tree-sharing-geometry/index.html#g08) · [定義と構成](https://sejiseji.github.io/tree-sharing-geometry/index.html#research)

[資料設計の方針・参考資料](docs/PRESENTATION-DESIGN.md)

<!-- /research-presentation-summary -->

[![G07 同一尺度の有限モデル比較](docs/media/g07/comparison.png)](https://sejiseji.github.io/tree-sharing-geometry/#g07)

**G07：ゲーム活用からの展開研究** — 初期枝と新枝の肥大、共同資源・空間解決、反復剪定を共通時計へ統合。3合成樹形×資源2条件×剪定時刻2条件の288時刻で直接・共有・逆列挙の全履歴一致。十分な資源の6条件で再剪定と再成長が成立し、有限資源では24時刻内に未成立。独立360時刻、Lean14補題＋5例。2D整数模式モデルであり、実植物・3D衝突・実時間高速化・ゲームへの新方式統合は未検証。 [図と結果](https://sejiseji.github.io/tree-sharing-geometry/#g07) · [定義・再現](research-g07-frozen-growth/README.ja.md)

[![G08 既存3個体の実描画](docs/media/g08/G08-ThreeTrees.png)](https://sejiseji.github.io/tree-sharing-geometry/#g08)

**G08：実3D樹形の接続・肥大・反復剪定** — 旧枝3,462本は元の断面中心接続を保持し、新芽は親の表面頂点を再計算して移送。12条件・288時刻一致、独立857表面接続、4,300新リング、47,112支払、6再剪定と再成長。Blender接続読戻し最大0.481µm、Lean10補題。地下根・旧枝伸長・連続衝突・生物学較正は対象外。 [実描画動画と比較](https://sejiseji.github.io/tree-sharing-geometry/#g08) · [定義・再現](research-g08-real-anchors/README.ja.md)

<a href="https://sejiseji.github.io/tree-sharing-geometry/#tcss"><img src="docs/media/tcss-v0.1/summer.png" width="49%" alt="夏の実描画"> <img src="docs/media/tcss-v0.1/late.png" width="49%" alt="晩秋の実描画"></a>

**TCSS v0.1：樹形色状態共有（色共有幾何との接続）** — 個体の形状を固定し、336,743面を256色応答クラスで復元。45,123,562面状態の直接比較が完全一致。通常シェーダーとのGPU性能差は未検証。 [定義・検証・再現](research-tcss-v0.1/README.ja.md) · [6状態の実描画](https://sejiseji.github.io/tree-sharing-geometry/#tcss)

[![48本の近景・遠景の実Godot描画](docs/media/v1.9-adaptive-forest/adaptive-forest-ja.png)](https://sejiseji.github.io/tree-sharing-geometry/#adaptive-forest)

**v1.9研究版：資源適応型描画選択（RARS）** — 29,412計測フレーム・123実画像比較、画面支持5%以内。48本の遠景でGodot報告バッファ64.9→21.8MiB。一方、プロセス全体のRSSは662.9→806.7MiBに増加。速度・メモリ目的に応じて直接法も選択。 [定義・実測・再現](research-v1.9-adaptive-forest/README.ja.md) · [解説ページ](https://sejiseji.github.io/tree-sharing-geometry/#adaptive-forest)

[![構築・CPU・GPU・メモリの実測比較](docs/media/v1.9-adaptive-forest/adaptive-performance-ja.png)](https://sejiseji.github.io/tree-sharing-geometry/#adaptive-forest)

[![48本の近景・遠景の実Godot描画](docs/media/v1.8-dynamic-observation/dynamic-observation-ja.png)](https://sejiseji.github.io/tree-sharing-geometry/#dynamic-observation)

**v1.8研究版：動的観測支持契約（DOSC）** — 12・48本の成長・剪定・移動視点に応じた四段階葉群選択。56実画像比較は画面支持5%以内、葉だけの時系列20遷移で支持外の差0。葉三角形合計57.0%減（GPU時間ではない）。 [定義・実測・再現](research-v1.8-dynamic-observation/README.ja.md) · [解説ページ](https://sejiseji.github.io/tree-sharing-geometry/#dynamic-observation)

[![旧・新支持と剪定の比較](docs/media/v1.8-dynamic-observation/dynamic-pruning-ja.png)](https://sejiseji.github.io/tree-sharing-geometry/#dynamic-observation)

[![48本の森林・150ステップの実3D描画](docs/media/v1.7-forest-growth/forest48.jpg)](https://sejiseji.github.io/tree-sharing-geometry/#forest-growth)

**v1.7研究版：動的器官森林共有（DOFS）** — 12・24・48本を個体ごとの環境に応じて生育させ、繰り返し剪定・再成長を検証。48本で11,503器官、空間索引の再構築129万件→差分更新11,891件、全状態の直接法との一致を確認。Lean 19定理・独立再生80.8万器官時刻。有限モデル・Blender実描画で、実植物やGodot統合の検証は未実施。 [図解と再現](research-v1.7-forest-growth/README.ja.md) · [公開ページ](https://sejiseji.github.io/tree-sharing-geometry/#forest-growth)

[![12本の森林生育・剪定・再成長の実描画11時点](docs/media/v1.7-forest-growth/forest-growth-preview.gif)](https://sejiseji.github.io/tree-sharing-geometry/#forest-growth)
[![中央2本の剪定から新たな枝が育つ比較](docs/media/v1.7-forest-growth/prune-regrow-forest-ja.jpg)](https://sejiseji.github.io/tree-sharing-geometry/#forest-growth)

*11時点の実レンダリングを7.2秒に並べたループ。連続時間のシミュレーション映像ではありません。*

[![成長・剪定・再成長の実3D早送り](docs/media/v1.6-coupled-growth/growth-pruning-preview.gif)](https://sejiseji.github.io/tree-sharing-geometry/#coupled-growth)

**v1.6研究版：生育・環境フィードバック連成** — 根の乾燥が冠と幹根の肥大まで波及し、剪定後に別の枝が育つ有限モデル。253,600成長許可の独立照合、Lean 15補題、Godot固定観測検査。 [12.4秒の動画・比較図を見る](https://sejiseji.github.io/tree-sharing-geometry/#coupled-growth) · [定義と検証・再現](research-v1.6-coupled-growth/README.ja.md)



[![4樹種の風による揺れの実Godot比較：上段は全形状、下段は混合パッチ](docs/media/watch/readme-motion.gif)](https://sejiseji.github.io/tree-sharing-geometry/#watch)

*楠・松・銀杏・杉の実動画を並べた2.4秒ループ。上段：全形状、下段：不透明＋切り抜きパッチ。同じ局所風位相・固定視点の比較です。LODの自動切替実演ではありません。*

**[13.5秒の比較動画を見る →](https://sejiseji.github.io/tree-sharing-geometry/#watch)** · [軽量MP4](docs/media/watch/comparison-ja.mp4) · [English](README.md)

[![同じ広葉樹型から生成した異なる3個体](docs/media/individual-environment/individual-comparison-ja.jpg)](https://sejiseji.github.io/tree-sharing-geometry/#individuals)

**個体差の追加検証：** 葉混在セル35→9、根混在セル17→10、通常/乾燥117/145ステップで成熟。 [比較図・再現](research-individual-environment/README.ja.md)

**v1.2研究版：四段階観測の自動選択** — 楠・杉が全4方式を実際に選択。未校正条件は直接描画へ。212観測の実描画照合、杉の新規作業フォルダ再現302画面一致。 [3.27秒の実比較動画](https://sejiseji.github.io/tree-sharing-geometry/#four-stage) · [定義・検証](research-v1.2-observation/README.ja.md)

**v1.5研究版：連続視点支持予算契約** — 単木256比較と4本森林24比較、支持外のRGB差0画素。固定レンダリング条件での支持上限であり、任意視点の作画品質保証ではありません。 [定義・実比較・再現](research-v1.5-continuous-view/README.ja.md)

**v1.4研究版：葉群粗密配置の環境適応** — 4樹種24条件・370件の採用遷移を独立全場評価と照合。葉数・木部・固定先端を保持した離散的造形選択です。 [実描画と定義](research-v1.4-environment/README.ja.md)

**v1.3研究版：複素位相因子共有（CPFS）** — 268群の風の共通時間因子。CPU計算は改善、GPUテクスチャ方式は杉で性能逆転のため既定不採用。 [実描画・定義・反例](research-v1.3-complex-phase/README.ja.md) · [公開図解](https://sejiseji.github.io/tree-sharing-geometry/#complex-phase)

杉16本の別条件計測（65 m・M4 Pro・影なし）では、葉LODから混合パッチに変更してGPU時間の中央値が2.22–2.36 msから1.29 msに、葉マスクIoUは .902 から .885 へ変化しました。効果は樹種や視点によって異なります。

[![4樹種×4方式のGodot実描画比較](docs/media/canopy/01-species-ja.png)](https://sejiseji.github.io/tree-sharing-geometry/#canopy)

[定義・用語索引](GLOSSARY.md) | [適用限界](LIMITATIONS.md) | [公開前確認](RELEASE-CHECKLIST.md) | [Reproduction / 再現](REPRODUCTION.md)

原版動画： [日本語](research-v1.1-canopy/media/video/TSG-canopy-comparison-ja.mp4) ／ [English](research-v1.1-canopy/media/video/TSG-canopy-comparison-en.mp4) ／ [字幕なし](research-v1.1-canopy/media/video/TSG-canopy-comparison-clean.mp4)（無音）。

TSGは、ゲーム・映像向けの有限な三次元樹形造形を対象とした、AI支援の研究プロトタイプです。幹、枝、葉、地下根を一つの構成として扱い、**共有できる構造・計算、個体ごとに保持する状態、観測に応じた表現を明示的な契約で分離する**ことを目指します。

この研究は、既存の植物モデリング・DAG圧縮・インスタンシング・LOD・画像ベース描画を置き換える新理論として主張するものではありません。初期の単純な樹形が自然な造形に結び付かなかった反例を踏まえ、以前のCanopy実モデルの形状規則、器官間の接続、独立計測、描画比較から積み直しています。

## 定義系統と解説図

![個体の幹・枝・根](docs/media/individual-environment/individual-structure-ja.jpg)

![近隣環境応答](docs/media/individual-environment/environment-ja.jpg)

![乾燥時の成長](docs/media/individual-environment/growth-ja.jpg)

![公開済みv1.0の定義系統](docs/media/v1-overview/04-definition-map-ja.png)

実描画を用いた解説： [幹・枝・葉・根の構成](docs/media/v1-overview/01-structure-ja.png) ／ [近隣環境・成長・剪定](docs/media/v1-overview/02-environment-growth-ja.png) ／ [視点LOD・奥行き代理](docs/media/v1-overview/03-observation-ja.png)。 [図版の出典と再生成](docs/media/v1-overview/SOURCES.md)。

### v1.1 追加研究プレビュー

[v1.1 葉群粗密配置と観測LOD](research-v1.1-canopy/README.ja.md) は四樹種の実描画・性能比較と[追加候補を含んだ定義系統図](docs/media/v1-overview/05-definition-map-candidates-ja.png) を収録。既存のv1.0の固定タグは維持し、v1.1時点の四段階自動切替は設計段階です。

## 1. 共通モデル

個体の状態を `S_i = (T_i, B_i, L_i, R_i, E_i, X_i)` と分けます。

- `T` 幹：中心線、断面半径、姿勢、局所形状。
- `B` 枝：親器官、接続ソケット、分岐と局所形状。
- `L` 葉：付着位置、密度、向き、形、色。
- `R` 根：幹・露出根との境界、地下根の形状と接続。
- `E` 環境：有限な光・空間・土壌の要求、供給、競合、依存関係。
- `X` 配置：個体の世界座標への変換。

器官ID、単位、親子関係、ソケット、属性を持つ有限構造とし、格納が独立であっても無条件に組み替えられるとはみなしません。器官間の接続契約や、対象となる有限環境の完全な依存キーを検査します。異なる個体が同じ接続型を使っても、位置や形、色は個別に保持できます。

観測契約 `O`（カメラ位置・姿勢、画角、解像度、光、時刻、遮蔽、評価対象）から描画表現を選択します。観測のために葉を簡略化しても、元の生育状態は変更しません。影・反射・別カメラは別の契約です。

生育の更新は、**不変スナップショット → 純粋な提案 → 競合解決・割当 → 次状態の確定**という順序を基本とします。局所提案の共有は、資源の個別配分結果や個体の履歴を複製する権利を意味しません。

## 2. 小構成

| 系統 | 定義 |
|---|---|
| 構造 | C01 STS 部分樹形共有、C02 OCTS 器官接続型共有、C03 FOCS 森林器官契約共有 |
| 更新 | U01 PCS 局所経路分離・再結合、U02 CGS 条件付き成長共有、U03 POGS 段階器官成長共有、U04 RGS 断面肥大共有、U05 剪定・再成長 |
| 環境 | E01 NES 近隣環境契約、E02 器官間資源輸送契約、E03 森林経時応答共有 |
| 観測 | V01 VCTS 視点条件付き樹形共有、V02 DLFS 深度層葉群共有、その下位条件 V02-A 許容誤差付き有限視点契約 |

安定ID、英語名、旧称、成立条件は[定義・用語索引](GLOSSARY.md)に整理しています。FOCSは構成契約の層であり、単独の圧縮アルゴリズムではありません。VCTS・DLFSは観測表現の選択であり、生育規則ではありません。

## 3. 個別試作で確認したこと

以下は各実験の指定標本・入力・条件で測定した値です。統合動作の結果とは区別します。

| 試作 | 確認した内容 |
|---|---|
| [初期有限木・STS/PCS/CGS](tsg-v1.0/README.ja.md) | 整数骨格の直接・DAG展開、局所編集、抽象予算の照合。対称人工例16,383節→51到達代表。全体速度の一般的な優位はなし。 |
| [Canopy/OCTS](tsg-canopy-foundation/NOTES.ja.md) | broad/openの旧メッシュ4配列の復元SHA一致。2樹形×2方向の実描画2,683,200画素差0。面接続型だけを共有し個体位置・色を保持。 |
| [地下根・FOCS](tsg-root-foundation/NOTES.ja.md) | 2個体22,245器官、独立辞書28型→共通14型、6メッシュの復元ハッシュ一致。旧幹／露出根の境界を実測。指定配列31,049,939→25,101,861 B（ファイル全体やVRAMではない）。 |
| [近隣環境・NES](tsg-nes/NOTES.ja.md) | 5,000有限配分ケースと400スナップショットの全場／差分比較。3個体で1スナップショット応答を描画。共有葉セル87→23、根終端共有セル11→4。混在セル数は衝突測定ではない。 |
| [段階器官成長・POGS](tsg-growth-history/NOTES.ja.md) | 30,165器官、200ティック、147,534成長許可を直接・局所・独立Rustで照合。成熟9メッシュの原本ハッシュ一致。監査用全計算を双方から除いたPython局所版は1.994→0.224秒、全組立・描画は含まない。 |
| [断面肥大・RGS](tsg-final-candidate/radial/README.ja.md) | 5,944木質／根器官、151,968リング総検査、81/81境界完全一致、内部ソケット最大0.862µm。成熟9メッシュ完全一致。 |
| [資源輸送・E02](tsg-final-candidate/transport/README.ja.md) | 3個体×3ノードの整数トークン輸送と1ティック遅延、独立参照と保存則。80ティック2条件480行、長期600ティック3,600行を照合。小規模時はキャッシュが遅く、直接を既定とする。 |
| [剪定・再成長・U05](tsg-final-candidate/prune/README.ja.md) | 成熟木から100木部・600葉を除去、新規141木部・736葉。保持器官の座標・色・接続と地下根不変。永続ID、独立保存モデル計測、1,200不正操作拒否。 |
| [森林経時応答・E03](tsg-final-candidate/forest_dynamic/README.ja.md) | 遮光・乾燥・個体除去・回復の32時刻、1,280器官応答と329追加節を独立照合。500乱数場遷移、既成列の保持。評価回数減であり、実時間高速化の実証ではない。 |
| [VCTS・投影LODと風](tsg-vcts-leaf/NOTES.ja.md) | 9,521葉の三角形161,857→19,042（遠景）、前景alphaソフトIoU約0.974。Godot Metalの個別遠景16本試験で直接GPU中央値1.691–2.012ms、適応0.792–0.815ms。全フレームは約16.6msで改善未確認。 |
| [DLFS・奥行き代理](tsg-dlfs/NOTES.ja.md) / [有限視点近似](tsg-dlfs/NOTES-APPROX.ja.md) | 固定視点で分割対照とRGBA代理のPNG完全一致、直接描画との差は398画素。深度代理は中間遮蔽の負例を改善するが、自由視点は保証されない。事前校正した動線24点中15点で代理採用、9点で直接に復帰。GPU性能逆転・準備費あり。 |

統合の結果は、個別演算の再現結果と分けて読みます。個別の合格を足し合わせても全演算の組合せの精緻化証明にはなりません。実測は対象となる統合モデル・実行経路・シーン・測定条件ごとに示すものです。

**[統合検証台と実描画・実測](tsg-final-candidate/integration/README.ja.md)**。コア検査は `python3 reproduce-core.py`、Godot検証台の資産生成は `python3 reproduce-demo.py`（BLENDER/GODOT環境変数で実行ファイルを指定可）。別の作業用コピーで実行してください。

## 4. 再現と検証の読み方

個別フォルダのREADMEまたはNOTESに実装・入力・再現コマンド・結果・負例を収録します。Rust/Lean 4.19/Python 3、Blender 4.3.2、Godot 4.8を使ったMacでの試作です（個別の依存は各章参照）。

- Leanは記述した有限不変量・条件についての証明です。実装全体の形式的精緻化や生物学的正しさを証明したものではありません。
- 直接参照計算、保存ファイル再読込、独立オラクル、実レンダーを区別します。
- 旧Canopyは同じseedの再生成が旧保存メッシュとビット一致しないため、保存された原本を基準とする試験と生成器の試験を分けています。
- 画像差は特定カメラ・光・レンダラーの条件です。別GPUで画像ハッシュ再現を無条件に要求しません。
- 各章の原本依存や任意の外部データの有無を確認してから再実行してください。配布物に入らない入力が必要な試験は、その試験の完全再現を未確認と区別します。

## 5. 先行研究に対する位置付け

植物環境の双方向モデル、自己組織化、空間競合、植物群インスタンシング、木のDAG圧縮、LOD、深度画像は既存の研究・技術です。本研究はそれらと比較可能な有限契約および実装の一例として公開する意図であり、学術的新規性・先行技術に対する一般優位を主張しません。

- [Visual Models of Plants Interacting with Their Environment (1996)](https://www.algorithmicbotany.org/papers/enviro.sig96.html)
- [Modeling Trees with a Space Colonization Algorithm (2007)](https://www.algorithmicbotany.org/papers/colonization.egwnp2007.html)
- [Self-organizing Tree Models for Image Synthesis (2009)](https://www.algorithmicbotany.org/papers/selforg.sig2009.html)
- [Realistic Modeling and Rendering of Plant Ecosystems (1998)](https://algorithmicbotany.org/papers/ecosys.sig98.html)
- [Tree self-nestedness / DAG research (2010)](https://algorithmicbotany.org/papers/selfnest.cbb2010.html)
- [Layered Depth Images (1998)](https://grail.cs.washington.edu/projects/ldi/)
- Godot公式の[Mesh LOD](https://docs.godotengine.org/en/stable/tutorials/3d/mesh_lod.html)・[HLOD / visibility ranges](https://docs.godotengine.org/en/stable/tutorials/3d/visibility_ranges.html)
- 林業試験場研究報告94号「樹木の根の形態と分布」[クスノキ発掘図 Fig.30, p.100](https://www.ffpri.go.jp/labs/kanko/94-1.pdf#page=103)（定性的な造形参照。原典の画像・PDFを配布する趣旨ではない）。

## 6. 適用範囲・ライセンス

有限ゲーム造形研究です。実植物の生長、物質輸送、力学、実時間の成長速度、種の同定、衝突の完全防止、自由視点の画質、一般的な高速化を保証しません。[適用限界](LIMITATIONS.md)を参照してください。

v1.0は[MITライセンス](LICENSE)で配布します。同梱の生成コード・生成モデル・描画例が対象です。引用先の論文・外部ソフトウェアは各権利者の条件に従い、本リポジトリでは再配布しません。
