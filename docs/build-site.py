"""Generate the static bilingual GitHub Pages reader for TSG. Run from any directory."""
from pathlib import Path
from html import escape
P=Path(__file__).resolve().parent
G="https://github.com/sejiseji/tree-sharing-geometry"
RAW="https://raw.githubusercontent.com/sejiseji/tree-sharing-geometry/main"
def link(path,label):
 return f'<a href="{escape(path,quote=True)}">{escape(label)}</a>'
def github(path,label):return link(G+"/blob/main/"+path,label)
def paths(path):return "media/v1-overview/"+path
def figure(path,title,caption):
 return f'<figure class="card"><h3>{escape(title)}</h3><a href="{path}" aria-label="{escape(title)}"><img src="{path}" loading="lazy" alt="{escape(title)}"></a><figcaption>{escape(caption)}</figcaption></figure>'
for ja in [True,False]:
 t=lambda j,e:j if ja else e
 L=t('ja','en');ext=t('ja','en');suffix=t('.ja','')
 title=t('樹形共有幾何','Tree Sharing Geometry')
 alternate=t('index.en.html','index.html');langtext=t('English','日本語')
 proj=t('有限の樹形を共有し、個体ごとの成長・環境・視点に応じた描画を分ける。','Sharing finite tree structure while separating growth, environment, and view-conditioned rendering.')
 nav=[('whole-growth',t('群拡張・全木成長','Group & whole-tree growth')),('g07',t('G07 ゲーム活用からの展開','G07 game-informed growth')),('g08',t('G08 実三次元接続','G08 3D attachments')),('tcss',t('TCSS 樹形×色','TCSS tree × color')),('adaptive-forest',t('v1.9 資源適応型描画選択','v1.9 adaptive rendering')),('dynamic-observation',t('v1.8 動的観測支持契約','v1.8 dynamic observation')),('forest-growth',t('v1.7 森林生育','v1.7 forest growth')),('coupled-growth',t('v1.6 成長・剪定','v1.6 growth and pruning')),('continuous-view',t('v1.5 連続視点','v1.5 continuous view')),('environment-adaptation',t('v1.4 環境適応','v1.4 environment adaptation')),('individuals',t('個体差・環境','Individuals and environment')),('complex-phase',t('v1.3 複素位相','v1.3 complex phase')),('four-stage',t('v1.2 自動切替','v1.2 adaptive')),('watch',t('比較動画','Video')),('overview',t('定義体系','Definition map')),('guides',t('仕組み','Guides')),('canopy',t('4樹種比較','Four species')),('research',t('研究・再現','Research'))]
 navhtml=''.join(link('#'+id,label) for id,label in nav)
 buttons=''.join(f'<button type="button" data-watch-lang="{a}" aria-pressed="{str(a==L).lower()}">{b}</button>' for a,b in [('ja','日本語'),('en','English'),('clean',t('字幕なし','No captions'))])
 originals=' / '.join(link(RAW+'/research-v1.1-canopy/media/video/TSG-canopy-comparison-'+a+'.mp4',b) for a,b in [('ja','日本語 12.2 MB'),('en','English 12.3 MB'),('clean',t('字幕なし 11.5 MB','No captions 11.5 MB'))])
 lightweight=' / '.join(link('media/watch/comparison-'+a+'.mp4',b) for a,b in [('ja','日本語'),('en','English'),('clean',t('字幕なし','No captions'))])
 page=f'''<!doctype html>
<html lang="{L}">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{title} | TSG</title>
<meta name="description" content="{escape(proj)}"><link rel="stylesheet" href="site.css"><link rel="stylesheet" href="watch.css">
<link rel="icon" href="favicon.svg"><link rel="alternate" hreflang="{t('en','ja')}" href="{alternate}"></head>
<body><header><div class="top"><a href="{G}">TSG · GitHub</a>{link(alternate,langtext)}</div>
<h1>{title}</h1><p class="subtitle">{proj}</p><nav aria-label="{t('ページ内移動','Page contents')}">{navhtml}</nav></header>
<main>
<section id="whole-growth"><h2>{t('全木の成長と剪定：群拡張から共通成長時計へ','Whole-tree growth and pruning: from groups to a common clock')}</h2>
<p>{t('同じ広葉樹の異なる3個体で、剪定側と残存側の実際の親→子の連鎖を30世代まで追跡。各個体の形状差と成長履歴を維持します。','Thirty parent-to-child generations in both regrowth and retained lineages, across three distinct broadleaf individuals.')}</p>
<figure class="card"><img src="media/whole-growth/long-growth-preview.gif" width="810" height="235" alt="{t('3個体の長期成長の実描画ループ','Actual growth preview of three trees')}"><figcaption>{t('左から幅広型・疎開型・傾斜型。8世代時点を抜粋した軽量ループ。','Broad, open and lean forms, left to right. Eight sampled generation states in a lightweight loop.')}</figcaption></figure>
<div class="grid long-growth-grid">
<figure class="card"><h3>{t('幅広型・30世代','Broad · 30 generations')}</h3><video id="long-growth-lead" controls playsinline muted autoplay loop preload="metadata" poster="media/whole-growth/broad-poster.jpg" width="1152" height="1000"><source src="media/whole-growth/broad-30-generations.mp4" type="video/mp4"></video><figcaption>{t('31実描画、12.1秒。','31 actual rendered states, 12.1 s.')} <a href="media/whole-growth/broad-30-generations.mp4">MP4</a></figcaption></figure>
<figure class="card"><h3>{t('疎開型・30世代','Open · 30 generations')}</h3><video controls playsinline muted loop preload="metadata" poster="media/whole-growth/open-poster.jpg" width="1152" height="1000"><source src="media/whole-growth/open-30-generations.mp4" type="video/mp4"></video><figcaption>{t('31実描画、12.1秒。','31 actual rendered states, 12.1 s.')} <a href="media/whole-growth/open-30-generations.mp4">MP4</a></figcaption></figure>
<figure class="card"><h3>{t('傾斜型・30世代','Lean · 30 generations')}</h3><video controls playsinline muted loop preload="metadata" poster="media/whole-growth/lean-poster.jpg" width="1152" height="1000"><source src="media/whole-growth/lean-30-generations.mp4" type="video/mp4"></video><figcaption>{t('31実描画、12.1秒。','31 actual rendered states, 12.1 s.')} <a href="media/whole-growth/lean-30-generations.mp4">MP4</a></figcaption></figure>
</div>
<p><strong>{t('幅広396・疎開396・傾斜308新枝。計1,100接続・4,400共通資源付与・52,656候補得点・1,097抽選を独立照合。','396 broad, 396 open, 308 lean new branches: 1,100 attachments, 4,400 shared-pool grants, 52,656 scores and 1,097 draws independently checked.')}</strong></p>
{figure('media/whole-growth/three-grown-individuals.png',t('成長後の異なる個体','Distinct individuals after growth'),t('30世代後の実描画。枝の持続系譜と終端側枝を分け、指数的な枝数増加を抑制。','Actual thirty-generation endpoints. Continuing lineages and terminal lateral shoots bound branching.'))}
<p>{github('research-g01-g06-whole-growth/g06-thirty-generations/README'+suffix+'.md',t('G06 定義・検証','G06 definition and checks'))}</p>
<p class="note">{t('有限の枝数・活動芽上限を付けた30世代の研究試験。経過年数や実植物の成長率、全器官の生物学的連成を意味しません。','Finite 30-generation experiment with bounded branches and active buds; not elapsed biological years or calibrated full-plant dynamics.')}</p>
<p><strong>{t('切断面ではなく近傍の新芽から成長し、残存枝も同じ時間軸で生育する。','Growth begins at nearby buds rather than cut surfaces, while surviving branches continue along the same timeline.')}</strong></p>
<figure class="card"><video controls playsinline muted loop preload="metadata" poster="media/whole-growth/whole-tree-before-after.png" width="1152" height="1000" aria-label="{t('全木同時生育の実描画','Actual concurrent whole-tree growth')}"><source src="media/whole-growth/concurrent-whole-tree.mp4" type="video/mp4"></video><figcaption>{t('G05：既存10主枝から70新枝、剪定系譜15新枝。9.6秒、33状態の実レンダリング。','G05: 70 new branches on ten surviving main limbs and 15 from the pruned lineage. 9.6 s, 33 actual rendered states.')}</figcaption></figure>
<div class="grid">
{figure('media/whole-growth/wound-bud-panel.png',t('傷面からではなく別の芽から','A distinct bud, not the wound'),t('G03の接写。23,125離散切断位置を独立照合。','G03 detail; 23,125 discrete cut positions independently compared.'))}
{figure('media/whole-growth/generation-four-stages.png',t('新枝の4世代','Four descendant generations'),t('G04の1→3→7→15枝。親の成長を条件として出生。','G04: 1→3→7→15 cumulative branches; parent growth precedes births.'))}
</div>
{figure('media/whole-growth/orbit-comparison.png',t('群軌道・許容誤差付き器官共有','Group orbits and bounded organ proxies'),t('G01：2mm葉代理の位置データ31.09%減。固定観測、実行時速度は未検証。','G01: 31.09% smaller leaf position payload at 2 mm; fixed view, runtime speed unverified.'))}
<p class="note">{t('モデルの定義・数値検証・造形を分離しています。生物学的な時刻、発芽確率、連続衝突や全体系統合を保証しません。','Definitions, numerical checks and geometry experiments are distinct. Biological time, bud probabilities, continuous collisions and full integration are not guaranteed.')}</p>
<p>{github('research-g01-g06-whole-growth/README'+suffix+'.md',t('G01–G06・共通成長時計の定義と再現','G01–G06 definitions and reproduction'))}</p>

</section>
<section id="g07"><h2>{t('G07：ゲーム活用からの展開研究','G07: game-informed extension')}</h2>
<p>{t('BranchGardenの試作を通じ、既存枝の肥大、成長日の順序依存、資源競合、反復剪定を明示的に扱う必要が見えました。G07は従来の共通時計を合成有限モデルで拡張します。','BranchGarden revealed the need to distinguish initial-branch radial growth, within-tick order dependence, resource competition and recurrent pruning. G07 extends the common clock in a synthetic finite model.')}</p>
{figure('media/g07/comparison.png',t('同一尺度の計算座標による比較図','Equal-scale diagram from computed coordinates'),t('上段：十分な資源。下段：有限資源。橙は剪定近傍芽の新枝、緑は通常新枝、金の環は傷面。実ゲーム描画ではありません。','Top: EASY supply. Bottom: finite supply. Orange: near-cut bud lineage; green: ordinary new growth; gold ring: wound. Not game rendering.'))}
<p><strong>{t('12条件・288時刻の直接法／局所共有法／逆列挙で全履歴一致。EASYの6条件で再剪定と再成長、有限資源では24時刻内に再剪定未成立。','Twelve conditions and 288 ticks: exact direct, cached and reversed-enumeration histories. All six EASY trials recut and regrow; finite-resource trials do not reach recutting within 24 ticks.')}</strong></p>
<p>{t('凍結提案→安定優先順位で水・炭素・空間・生存枠を共同解決→確定→接続移送。独立リプレイ360時刻・1,636提案・965支払・126出生・2,869接続・21剪定。Lean14補題＋5例。','Freeze proposals, jointly resolve water/carbon/space/live capacity by stable priority, then commit and transport anchors. Independent replay: 360 ticks, 1,636 proposals, 965 grants, 126 births, 2,869 attachments, 21 cuts. Lean 14 lemmas and 5 examples.')}</p>
<p class="note">{t('2D整数の合成樹形。生物学的較正、連続3D衝突、実時間高速化、ゲームへの実装統合は未検証。有限資源で永久に再剪定できないという主張ではありません。','Synthetic 2D integer forms. Biological calibration, continuous 3D collisions, runtime speedup and game integration remain unverified. No claim that finite-resource branches can never become cuttable.')}</p>
<p>{github('research-g07-frozen-growth/README'+suffix+'.md',t('G07 定義・検証・再現','G07 definition, evidence and reproduction'))} · {link('https://sejiseji.github.io/BranchGarden/', 'BranchGarden')}</p></section>
<section id="g08"><h2>{t('G08：実三次元樹形の接続・肥大・反復剪定','G08: 3D attachments, radial growth and recurrent pruning')}</h2>
<p>{t('G06の実3樹形にG07の凍結提案を適用。既存の中心接続型と新芽の表面接続型を区別し、親の肥大後の表面座標を子孫へ伝播します。','Apply G07 frozen proposals to the three existing G06 trees. Distinguish embedded centre attachments from surface-vertex attachments and propagate anchor changes.')}</p>
<figure class="card"><video controls playsinline muted loop preload="metadata" width="720" height="680" poster="media/g08/{t('G08-AnchorCloseup.png','G08-AnchorCloseup-en.png')}"><source src="media/g08/G08-Recut.mp4" type="video/mp4"></video><figcaption>{t('幅広型の24実レンダー、11.77秒、接続診断のため周囲枝葉を非表示。','24 actual broad-form renders, 11.77 s; surrounding branches and leaves hidden for attachment diagnosis.')}</figcaption></figure>
{figure('media/g08/'+t('G08-ThreeTrees.png','G08-ThreeTrees-en.png'),t('原形・EASY・有限資源','Original, EASY and finite supply'),t('元3個体、同一個体の固定カメラ。','Three source individuals, fixed camera per tree.'))}
{figure('media/g08/'+t('G08-AnchorCloseup.png','G08-AnchorCloseup-en.png'),t('表面接続接写','Surface attachment closeups'),t('十分な資源で再剪定と脇芽出生。有限資源では24時刻内閾値未達。','EASY recutting and near-cut bud birth; finite resources do not reach the threshold in 24 ticks.'))}
<p><strong>{t('288時刻の直接・共有・逆列挙一致。独立180,768提案・47,112付与・857表面接続・4,300新リング・6再剪定。Blender実メッシュ基底誤差最大0.481µm、Lean10補題＋3例。','288 exact direct/cached/reverse histories. Independent 180,768 proposals, 47,112 grants, 857 surface attachments, 4,300 new rings and 6 recuts. Blender mesh base error ≤0.481 μm; Lean 10 lemmas and 3 examples.')}</strong></p>
<p class="note">{t('有限のサンプルリング契約。旧枝伸長、地下根連成、連続3D衝突、植物生理、実時間性能、ゲーム統合は本研究の検証範囲外。旧剪定痕の丸点は診断マーカー。','Finite sampled ring contract, not old-branch elongation, underground coupling, continuous 3D collisions, plant physiology, runtime performance or game integration. The old wound dot is a diagnostic marker.')}</p>
<p>{github('research-g08-real-anchors/README'+suffix+'.md',t('G08 定義・検証・再現','G08 definition, evidence and reproduction'))}</p></section>
<section id="tcss"><h2>{t('TCSS v0.1 樹形色状態共有','TCSS v0.1 Tree Color State Sharing')}</h2>
<div class="grid">
{figure('media/tcss-v0.1/summer.png',t('夏','Summer'),t('3個体の形状・視点・照明を固定。','Three distinct individuals; fixed geometry, view and lighting.'))}
{figure('media/tcss-v0.1/late.png',t('晩秋','Late autumn'),t('色状態のみ変更。','Only the color state changes.'))}
</div>
<p><strong>{t('336,743面・256応答クラス。45,123,562面状態の直接比較が完全一致。Lean14定理・Rust4テスト・独立Python照合。','336,743 faces; 256 response classes; 45,123,562 exact direct comparisons. 14 Lean theorems, 4 Rust tests, independent Python verification.')}</strong></p>
<div class="grid">
{figure('media/tcss-v0.1/early.png',t('紅葉途中','Early autumn'),t('個体ごとに異なる紅葉応答。','Individual phenology responses.'))}
{figure('media/tcss-v0.1/golden.png',t('共通光色','Common light tint'),t('共有する光色の入力を変更。','Change the shared light-color input.'))}
{figure('media/tcss-v0.1/shade.png',t('局所遮光','Regional shade'),t('24クラス、13,953面に局所影響。','24 classes and 13,953 affected faces.'))}
{figure('media/tcss-v0.1/individual.png',t('中央木だけの偏差','Middle-tree response'),t('60クラス、49,752葉面に影響。','60 classes and 49,752 affected leaf faces.'))}
</div>
<p class="note">{t('見た目は通常のシェーダーでも再現可能。本研究は応答同値と支持差分の契約。GPU速度・植物生理・学術的新規性は未検証。','A conventional shader can reproduce the appearance. TCSS defines response equivalence and local support updates; GPU speed, plant physiology and scholarly novelty are unverified.')}</p>
<p>{github('research-tcss-v0.1/README'+suffix+'.md',t('TCSS 定義・検証・再現','TCSS definition, evidence and reproduction'))} · {link('https://github.com/sejiseji/color-sharing-geometry',t('色共有幾何','Color Sharing Geometry'))}</p></section>
<section id="adaptive-forest"><h2>{t('v1.9 資源適応型描画選択（RARS）','v1.9 Resource-Adaptive Rendering Selection (RARS)')}</h2>
<figure class="card"><a href="media/v1.9-adaptive-forest/adaptive-forest-{L}.png"><img src="media/v1.9-adaptive-forest/adaptive-forest-{L}.png" width="1600" height="1040" alt="{t('48本の近景・遠景の実Godot描画','Actual Godot renders of 48 trees')}" fetchpriority="high"></a><figcaption>{t('48本の近景・遠景の実Godot描画','Actual Godot renders of 48 trees')}</figcaption></figure>
<p><strong>{t('29,412計測フレーム・123実画像比較、画面支持5%以内。48本の遠景でGodot報告バッファ64.9→21.8MiB。一方、プロセス全体のRSSは662.9→806.7MiBに増加。速度・メモリ目的に応じて直接法も選択。','29,412 measured test frames and 123 image comparisons within the 5% screen-support budget. Distant 48-tree buffer memory: 64.9 to 21.8 MiB, while process RSS rose from 662.9 to 806.7 MiB. The policy also selects direct rendering depending on speed and memory objectives.')}</strong></p>
{figure('media/v1.9-adaptive-forest/adaptive-performance-'+L+'.png',t('構築・CPU・GPU・メモリの実測比較','Measured setup, CPU, GPU and memory comparison'),t('短い8フレーム×2場面では64MiB優先が代理（費用指標213ms）、128MiB優先が直接（56ms）。CPU/GPU時間と構築費の和はFPSや実経過時間とは異なる。','For two 8-frame episodes, 64 MiB preference chose proxy (213 ms resource score), 128 MiB preference chose direct (56 ms). The additive setup/CPU/GPU resource score is not FPS or wall time.'))}
<p class="note">{t('全体のメモリ削減・一般的高速化・FPSは保証しない。誤差の安全条件を費用予測から独立に維持する。','No overall memory reduction, general speedup or FPS guarantee. Error safety is independent of cost predictions.')}</p>
<p>{github('research-v1.9-adaptive-forest/README'+suffix+'.md',t('v1.9 定義・検証・再現','v1.9 definition, evidence and reproduction'))}</p></section>
<section id="dynamic-observation"><h2>{t('v1.8 動的観測支持契約（DOSC）','v1.8 Dynamic Observation Support Contract (DOSC)')}</h2>
<figure class="card"><a href="media/v1.8-dynamic-observation/dynamic-observation-{L}.png"><img src="media/v1.8-dynamic-observation/dynamic-observation-{L}.png" width="1600" height="1040" alt="{t('48本の近景・遠景の実Godot描画','Actual Godot renders of 48 trees')}" fetchpriority="high"></a><figcaption>{t('48本の近景・遠景の実Godot描画','Actual Godot renders of 48 trees')}</figcaption></figure>
<p><strong>{t('12・48本の成長・剪定・移動視点に応じた四段階葉群選択。56実画像比較は画面支持5%以内、葉だけの時系列20遷移で支持外の差0。葉三角形合計57.0%減（GPU時間ではない）。','Four leaf levels on growing 12- and 48-tree forests. All 56 image comparisons were within a 5% screen-support budget; 20 leaf-only temporal transitions had zero differences outside support. Leaf triangles decreased 57.0% (not GPU time).')}</strong></p>
{figure('media/v1.8-dynamic-observation/dynamic-pruning-'+L+'.png',t('旧・新支持と剪定の比較','Old and new supports after pruning'),t('固定視点・固定風位相の葉の時系列変化。旧支持だけでは208画素、新支持だけでは200画素を見落とす実例。','Fixed-view, fixed-wind leaf-only changes. Old-only support missed 208 pixels; new-only support missed 200.'))}
<p class="note">{t('画質全般、影・反射、GPU時間、実植物の生育そのものの保証ではありません。','Not a perceptual, shadow/reflection, GPU-time or actual plant-growth guarantee.')}</p>
<p>{github('research-v1.8-dynamic-observation/README'+suffix+'.md',t('v1.8 定義・検証・再現','v1.8 definition, evidence and reproduction'))}</p></section>
<section id="forest-growth"><h2>{t('v1.7 森林が育つ、剪定する、また育つ','v1.7 Growing, pruning and regrowing a forest')}</h2>
<figure class="card"><a href="media/v1.7-forest-growth/forest48.jpg"><img src="media/v1.7-forest-growth/forest48.jpg" width="1500" height="1000" alt="{t('48本の森林のBlender実描画','Actual Blender render of 48 trees')}" fetchpriority="high"></a><figcaption>{t('48本・150ステップ、11,503器官。近隣環境に応じた新生器官から実3D生成。','48 trees, 150 ticks, 11,503 organs. Actual 3D geometry from environment-dependent organ births.')}</figcaption></figure>
<p><strong>{t('空間索引の再構築129万件から差分更新11,891件へ。全整数状態・収支・成長履歴が直接法と一致。','1,291,588 spatial-index reconstruction visits versus 11,891 incremental updates, with exact agreement in integer states, balances and growth history.')}</strong></p>
<p>{t('12本の独立照合808,301器官時刻、24・48本の直接／差分比較、Lean 19定理。48本の監査込みCPU時間12.99→11.68秒（単回計測）。','808,301 independently replayed organ-ticks for 12-tree trials, direct/incremental checks for 24 and 48 trees, 19 Lean theorems. Audit-inclusive CPU time 12.99→11.68 s for 48 trees (single run).')}</p>
<div class="grid">
{figure('media/v1.7-forest-growth/forest-growth-preview.gif',t('森林の生育と2回の剪定','Forest growth and two pruning cycles'),t('11時点の実描画、7.2秒のループ。連続時間のシミュレーション映像ではない。','11 rendered snapshots in a 7.2 s loop, not continuous-time simulation footage.'))}
{figure('media/v1.7-forest-growth/forest12-roots.jpg',t('12本の地下根系','Root systems of 12 trees'),t('根・幹・枝・葉を同じ器官グラフから生成。','Roots, trunks, branches and foliage from one organ graph.'))}
</div>
{figure('media/v1.7-forest-growth/prune-regrow-forest-'+L+'.jpg',t('中央2本の剪定と新しい枝','Repeated pruning and new branches on two central trees'),t('乾燥・遮光条件。1回目に107器官、2回目に104器官を除去し、切除部から80／57器官が新生。','Drought and shade. 107 and 104 organs removed; 80 and 57 new organs at the cut hosts, by the stated observation ticks.'))}
<p class="note">{t('有限の整数モデルとBlender実描画。植物生理、連続曲線の非交差、肥料・土壌水分在庫、Godotへの統合は未検証。更新対象の減少は全処理時間の減少と同一ではありません。','Finite integer model and actual Blender renders. Plant physiology, continuous collision, fertilizer/soil water stocks and Godot integration remain unverified. Fewer index updates do not imply the same overall speedup.')}</p>
<p>{github('research-v1.7-forest-growth/README'+suffix+'.md',t('v1.7 定義・検証・再現','v1.7 definition, checks and reproduction'))}</p>
</section>
<section id="coupled-growth"><h2>{t('v1.6 成長、剪定、再成長','v1.6 Growth, pruning and regrowth')}</h2>
<div class="watch-grid"><figure class="card watch-player growth-player">
<video id="growth-video" controls playsinline muted loop preload="metadata" poster="media/v1.6-coupled-growth/decoded-t272.jpg" width="800" height="960" aria-label="{t('成長と剪定再成長の実3D動画','Actual 3D growth and pruning timelapse')}">
<source src="media/v1.6-coupled-growth/TSG-growth-prune-regrowth.mp4" type="video/mp4">{t('動画は下のリンクからも再生できます。','The MP4 may also be opened directly.')}</video>
<figcaption>{t('12.4秒・無音・72枚の実描画。成長→新しい枝の再成長。','12.4 s, silent, 72 actual renders. Growth, pruning, new branch growth.')}</figcaption></figure>
<div class="watch-details"><p><strong>{t('根の乾燥が枝葉と幹根の肥大へ波及し、剪定した枝の代わりに新しい枝が育つ。','Root drought affects crown and radial growth; new branches replace pruned structures.')}</strong></p>
<p>{t('中央の木の96ステップ時冠段階：通常26,422／乾燥1,831。剪定後の成熟は通常272／再乾燥・遮光317ステップ。','Middle tree at tick 96: 26,422 normal vs 1,831 drought crown stages. Regrowth completes at ticks 272 vs 317.')}</p>
<p>{t('253,600成長許可の独立照合・3,534資源収支検査・Lean15補題・Godot固定観測と改訂拒否を検証。','253,600 independently checked grants, 3,534 resource balances, 15 Lean lemmas and Godot fixed-view revision checks.')}</p>
<p class="note">{t('抽象成長段階と整数トークンによる有限造形モデル。植物の実測や自由視点の作画品質保証ではありません。','Finite geometry model using abstract stages and integer tokens, not plant measurements or a free-view quality guarantee.')}</p>
<p>{github('research-v1.6-coupled-growth/README'+suffix+'.md',t('v1.6 定義・検証・再現','v1.6 definition, evidence and reproduction'))} · {link('media/v1.6-coupled-growth/TSG-growth-prune-regrowth.mp4',t('MP4を直接開く（約2MB）','Open MP4 directly (~2 MB)'))}</p></div></div>
<div class="grid">
{figure('media/v1.6-coupled-growth/coupled-growth-'+L+'.jpg',t('乾燥の影響が幹・枝・葉へ伝わる','Root drought affects crown and radial growth'),t('同じ96ステップの実描画。','Actual renders at the same tick 96.'))}
{figure('media/v1.6-coupled-growth/coupled-pruning-'+L+'.jpg',t('剪定から異なる形の再成長へ','Pruning and growth of a new branch'),t('保持した器官の形状・接続は維持。','Retained organ geometry and attachments preserved.'))}
</div></section>
<section id="continuous-view"><h2>{t('v1.5 連続視点と森林の支持予算','v1.5 Continuous-view and forest support budgets')}</h2>
{figure('media/v1.5-continuous-view/forest-budget-'+L+'.png',t('杉4本の合併支持と実差画素','Union support and actual changed pixels for four cedars'),t('保守支持の画素集合を合併し画面予算を検査する。','Conservatively union projected pixel support and check the screen budget.'))}
<p><strong>{t('単木256比較＋森林24比較。支持外のRGB差0画素。','256 single-tree + 24 forest comparisons; zero changed RGB pixels outside certified support.')}</strong></p>
<p class="note">{t('固定の不透明・切り抜き主描画条件。影、反射、未知の変形、一般的GPU高速化は未保証。','Fixed opaque/cutout primary-render profile; no general guarantees for shadows, reflections, unknown deformation or GPU speed.')}</p>
<p>{github('research-v1.5-continuous-view/README'+suffix+'.md',t('v1.5 定義・検証・再現','v1.5 definition, evidence and reproduction'))}</p></section>
<section id="environment-adaptation"><h2>{t('v1.4 葉群粗密配置の環境適応','v1.4 Environment-adaptive foliage layout')}</h2>
{figure('media/v1.4-environment/comparison-'+L+'.jpg',t('近隣個体に対する葉群の応答','Foliage response to adjacent individuals'),t('楠・銀杏の実描画。葉数・木部・固定先端を保持した離散選択。','Actual camphor and ginkgo renders. Discrete choices retain leaf counts, wood and fixed tips.'))}
<p><strong>{t('四樹種24条件、8,580提案、370採用遷移を独立全場評価と照合。','Four species, 24 scenarios, 8,580 proposals and 370 accepted transitions checked independently.')}</strong></p>
<p class="note">{t('競合セル対数は代理指標。実受光量・衝突や生物学的生長を証明するものではない。','Cell-pair competition is a proxy, not physical illumination, collision or biological growth.')}</p>
<p>{github('research-v1.4-environment/README'+suffix+'.md',t('v1.4 定義・検証・再現','v1.4 definition, evidence and reproduction'))}</p></section>
<section id="individuals"><h2>{t('同じ生成規則、異なる樹形','One generator, distinct trees')}</h2>
{figure('media/individual-environment/individual-comparison-'+L+'.jpg',t('個体ごとの樹形','Individual tree forms'),t('同じ広葉樹の生成規則から異なる枝・葉・幹・根を生成。','Distinct branches, foliage, trunks and roots from one broadleaf generator.'))}
<p><strong>{t('25,628器官の接続型を14種類に共有し、9メッシュを完全復元。','25,628 organs, 14 shared connectivity types, nine exactly reconstructed meshes.')}</strong></p>
<div class="grid">
{figure('media/individual-environment/individual-structure-'+L+'.jpg',t('個体の構造と根','Individual structures and roots'),t('個体固有の座標と接続先を保持。','Individual coordinates and sockets retained.'))}
{figure('media/individual-environment/environment-'+L+'.jpg',t('近隣環境への応答','Neighborhood response'),t('葉混在セル35→9、根混在セル17→10。','Mixed leaf cells 35→9; root cells 17→10.'))}
{figure('media/individual-environment/growth-'+L+'.jpg',t('乾燥条件と成長履歴','Drought and growth history'),t('通常117、乾燥145ステップで成熟。','Maturity: 117 normal, 145 drought ticks.'))}
</div><p class="note">{t('有限造形モデル。混在セルは代理指標。実植物の成長・物理的衝突は未検証。','Finite modeling experiment; mixed cells are a proxy, not physical collision or biological growth.')}</p>
<p>{github('research-individual-environment/README'+suffix+'.md',t('実測・再現・適用限界','Evidence, reproduction and limitations'))}</p></section>
<section id="complex-phase"><h2>{t('v1.3 複素位相因子共有','v1.3 Complex phase factor sharing')}</h2>
<div class="watch-grid"><figure class="card"><a href="media/v1.3-complex-phase/phase-{L}.gif"><img src="media/v1.3-complex-phase/phase-{L}.gif" alt="{t('直接・複素位相の楠と杉の実描画','Actual direct and complex-phase camphor and cedar renders')}" width="720" height="800"></a><figcaption>{t('同位相の実Godot描画を並べた短いGIF。左が直接、右が複素因子の試作。','Short GIF of matched actual Godot render frames. Direct left, complex factor prototype right.')}</figcaption></figure>
<div class="watch-details"><p><strong>{t('風の時間因子を共通化：CPUの群振動計算166.2→31.2ms（256組・240時刻）。','Shared temporal wind factor: CPU scalar evaluation 166.2→31.2ms (256 copies, 240 ticks).')}</strong></p>
<p>{t('群固有の位相と個体位置は保持。同一周波数・時刻基準でのみ共有します。固定軸の回転に限る代数モデルで、一般3D回転とは区別。','Group phase and world placement remain individual; share only matching frequencies and clock bases. Fixed-axis algebra is not general 3D rotation.')}</p>
<p class="note">{t('GPUでは杉が遅くなり、平均画像差が小さくても局所差が残りました。GPU既定採用を拒否。80画像組・異軸と時間範囲の反例を収録。','Cedar GPU performance regressed, and small mean image differences still included local differences. The GPU prototype is not adopted by default. Includes 80 image pairs and axis/time counterexamples.')}</p>
<p>{github('research-v1.3-complex-phase/README'+suffix+'.md',t('v1.3 定義・実測・再現','v1.3 definition, measurements and reproduction'))} · {link('media/v1.3-complex-phase/phase-'+L+'.png',t('静止画','Still image'))}</p>
</div></div></section>
<section id="four-stage"><h2>{t('v1.2 四段階観測の自動選択','v1.2 Four-stage automatic selection')}</h2>
<figure class="card"><video controls playsinline preload="metadata" poster="media/v1.2-observation/{t('far-comparison.png','far-comparison-en.png')}" width="1440" height="820" aria-label="{t('杉の自動切替比較','Automatic cedar comparison')}"><source src="media/v1.2-observation/{t('TSG-V01B-cedar.mp4','TSG-V01B-cedar-en.mp4')}" type="video/mp4"></video>
<figcaption>{t('Godot実描画、3.27秒・無音。左は直接、右は4段階選択。中央拡大と実画角を同時表示。','Actual Godot frames, 3.27 s, silent. Direct vs adaptive; enlarged crop and actual-view inset.')}</figcaption></figure>
<p><strong>{t('杉の同一動線で描画プリミティブ約53.5%減。4樹種212観測の描画が検証済み画像と一致。','Cedar route: about 53.5% fewer rendered primitives. 212 observation images match their verified references.')}</strong></p>
<p class="note">{t('有限の校正済み動線のみ。未知観測は直接法。松は品質条件で全候補を拒否。GPU計測はばらつきがあり一般高速化は未検証。','Finite certified route only; unknown conditions revert to direct. Pine rejected all approximations. GPU timing varied; general speedup unverified.')}</p>
<p>{github('research-v1.2-observation/README'+suffix+'.md',t('v1.2 定義・測定・再現','v1.2 definition, measurements and reproduction'))} · {link('media/v1.2-observation/'+t('TSG-V01B-cedar.mp4','TSG-V01B-cedar-en.mp4'),t('MP4を開く','Open MP4'))}</p></section>
<section id="watch"><h2>{t('4樹種を、同じ風位相で比較','Compare four species at matched wind phase')}</h2>
<div class="watch-grid"><figure class="card watch-player">
<video id="comparison-video" data-lang="{L}" controls playsinline preload="metadata" poster="media/watch/poster-{L}.jpg" width="1080" height="1440" aria-label="{t('4樹種の描画方式比較','Four-species rendering comparison')}">
<source src="media/watch/comparison-{L}.mp4" type="video/mp4">{t('動画を再生できない場合は下のMP4リンクを開いてください。','If video is unsupported, open the MP4 link below.')}</video>
<figcaption>{t('Godot実描画・13.5秒・無音。上下左右4方式を同時比較。','Actual Godot captures · 13.5 s · silent. Four modes shown side by side.')}</figcaption>
</figure><div class="watch-details">
<div class="watch-choices" role="group" aria-label="{t('比較動画の言語','Video language')}">{buttons}</div>
<p>{t('楠、クロマツ、銀杏、杉の順。全形状、葉LOD、混合切り抜き、不透明＋切り抜きパッチを、同一27 m視点・同一風時刻で見比べます。','Camphor, Japanese black pine, ginkgo and Japanese cedar. Compare full geometry, leaf LOD, mixed cutout and opaque/cutout patches at the same 27 m view and shader time.')}</p>
<p><strong>{t('杉：GPU時間中央値 2.22–2.36 → 1.29 ms、葉マスクIoU .902 → .885。','Cedar: GPU median 2.22–2.36 → 1.29 ms; leaf-mask IoU .902 → .885.')}</strong></p>
<p class="note">{t('動画は固定の4描画方式の比較です。v1.1動画は四段階自動切替の実演ではありません。杉のGPU時間は別条件（16本・65 m・影なし・M4 Pro）の既往計測です。','The video compares four fixed rendering modes; online four-stage switching is not implemented. Cedar GPU times are from a separate prior test (16 trees, 65 m, shadows off, M4 Pro).')}</p>
<p class="small">{t('軽量MP4を直接開く：','Open lightweight MP4:')} {lightweight}</p>
<p class="small">{t('オリジナル動画を開く／保存：','Open or save the original videos:')} {originals}</p>
<p class="video-error small" hidden>{t('プレーヤーが読み込めない場合、上の軽量MP4か原版を直接開けます。','If playback fails, open a lightweight MP4 or original above.')}</p>
<p class="small">{link('media/watch/README.md',t('動画の出典・再現・検査','Video sources, regeneration and checks'))} · {github('research-v1.1-canopy/media/video/README.ja.md',t('原版の再現','Original video provenance'))}</p>
</div></div></section>
<section id="overview"><h2>{t('幹・枝・葉・根をひとつの樹形として扱う','Trunk, branches, leaves and roots form one tree')}</h2>
<p>{t('個体の構造、更新、近隣環境、カメラからの観測を分け、それぞれの成立条件の下でのみ共有します。単純な骨格の合成だけで自然な見た目が得られるわけではありません。','Structure, updates, neighborhood environment and camera observations are separate contracts. Sharing is allowed only when the appropriate conditions hold; combining simple skeletons alone does not ensure natural appearance.')}</p>
{figure(paths('04-definition-map-'+L+'.png'),t('公開済みv1.0の定義体系','Published v1.0 definition map'),t('構造・更新・環境・観測の4系統。','Four families: structure, update, environment, observation.'))}
</section>
<section id="guides"><h2>{t('観測・描画と追加定義','Observation, rendering and extended definitions')}</h2><div class="grid">
{figure(paths('03-observation-'+L+'.png'),t('視点LOD・奥行き代理','View-conditioned LOD and depth proxy'),t('観測契約と描画上の近似。','Observation contracts and rendering approximations.'))}
{figure(paths('05-definition-map-candidates-'+L+'.png'),t('追加研究v1.1と設計候補','v1.1 research and design candidates'),t('公開済みv1.0に追加候補を明示。','Separates new candidates from published v1.0 contracts.'))}
</div><p class="small">{github('docs/media/v1-overview/SOURCES.md',t('図版の出典・再生成','Figure sources and regeneration'))}</p></section>
<section id="canopy"><h2>{t('4樹種の実描画と候補の境界','Four-species renders and candidate boundaries')}</h2>
<p>{t('28 mでの通常形状／粗密形状／葉LOD／混合代理を比較。松・銀杏・杉は形態を参考にした独自ゲーム造形で、実在個体を計測したものではありません。','At 28 m, compare ordinary geometry, authored density, leaf LOD and mixed proxies. Pine, ginkgo and cedar are original illustrative game models, not measured specimens.')}</p>
{figure('media/canopy/01-species-'+L+'.png',t('4樹種・4方式','Four species, four modes'),t('Godot実描画を比較用に拡大。','Actual Godot renders, enlarged for inspection.'))}
<div class="grid">
{figure('media/canopy/02-stages-'+L+'.png',t('四段階観測の設計候補','Four-stage observation design candidate'),t('四段階のオンライン自動切替実装ではない。','Does not demonstrate implemented four-stage online switching.'))}
{figure('media/canopy/03-evidence-'+L+'.png',t('杉の結果と反例','Cedar results and counterexamples'),t('選んだ条件では効果あり。全樹種に外挿しない。','Promising under stated conditions; do not generalize to all species.'))}
</div>
<h3>{t('葉LOD → 混合パッチ：実測例','Leaf LOD → mixed patches: measured example')}</h3>
<p class="small">{t('Godot 4.8 Mobile Metal、M4 Pro・720×720・16本・65 m・影なし。GPU時間は2回の中央値範囲、IoUは3方向×2位相。葉三角形は木部を除外。','Godot 4.8 Mobile Metal; M4 Pro, 720×720, 16 trees, 65 m, shadows off. GPU ranges: medians of two runs; IoU: 3 views × 2 phases. Woody triangles excluded.')}</p>
<div class="table-scroll" tabindex="0" role="region" aria-label="{t('計測比較表','Measurement comparison')}"><table><thead><tr><th>{t('樹種','Species')}</th><th>{t('葉三角形','Leaf triangles')}</th><th>GPU ms</th><th>{t('葉マスクIoU','Leaf mask IoU')}</th></tr></thead><tbody>
{''.join(f'<tr><th scope="row">{t(j,e)}</th><td>{tri}</td><td>{gpu}</td><td>{iou}</td></tr>' for j,e,tri,gpu,iou in [('楠','Camphor','19,042 → 13,150','1.37–1.46 → 1.34–1.35','.921 → .789'),('松','Pine','78,400 → 26,032','1.45–2.27 → .83–.86','.697 → .479'),('銀杏','Ginkgo','61,300 → 27,761','.89–1.03 → .79','.966 → .751'),('杉','Cedar','144,872 → 63,455','2.22–2.36 → 1.29','.902 → .885')])}
</tbody></table></div>
<p class="note">{t('杉が有望。一方で楠の塊感、松の針葉喪失、銀杏の扇形・空隙変化があり、近景や許容誤差を超える場合は既存葉LODを優先します。一般的な高速化やFPS、任意視点・機種の保証は未検証。','Cedar is the promising case. Camphor gains chunky masses, pine loses needles, and ginkgo loses fan shape and gaps. Prefer ordinary leaf LOD at close range or when visual budgets fail. General speedups, FPS, arbitrary views and other devices are unverified.')}</p>
<p class="small">{github('research-v1.1-canopy/README'+suffix+'.md',t('v1.1研究版の全文','Full v1.1 research preview'))} · {github('research-v1.1-canopy/media/extension/README.md',t('図版の出典・再生成','Figure sources and regeneration'))}</p>
</section>
<section id="research"><h2>{t('定義・旧版・検証・再現','Definitions, previous versions and verification')}</h2><ul class="direct">
{''.join('<li>'+a+'</li>' for a in [
 github('README'+suffix+'.md',t('研究全体のREADME','Full research README')),
 github('GLOSSARY.md',t('正式な定義・用語索引','Definition and glossary')),
 github('LIMITATIONS.md',t('適用限界・未検証事項','Limitations and unverified items')),
 link(G+'/tree/v1.0',t('v1.0固定版','Fixed v1.0 release')),
 link(G+'/tree/v1.1-research',t('v1.1研究固定版','Fixed v1.1 research release')),
 link(G+'/tree/v1.2-research',t('v1.2研究固定版','Fixed v1.2 research release')),
 link(G+'/tree/v1.3-research',t('v1.3研究固定版','Fixed v1.3 research release')),
 link(G+'/tree/v1.4-research',t('v1.4研究固定版','Fixed v1.4 research release')),
 link(G+'/tree/v1.5-research',t('v1.5研究固定版','Fixed v1.5 research release')),
 link(G+'/tree/v1.8-research',t('v1.8研究固定版','Fixed v1.8 research release')),
 link(G+'/tree/v1.9-research',t('v1.9研究固定版','Fixed v1.9 research release')),
 link(G+'/tree/v1.7-research',t('v1.7研究固定版','Fixed v1.7 research release')),
 link(G+'/tree/v1.6-research',t('v1.6研究固定版','Fixed v1.6 research release')),
 github('research-v1.3-complex-phase/README'+suffix+'.md',t('v1.3 複素位相研究','v1.3 complex-phase study')),
 github('research-v1.2-observation/README'+suffix+'.md',t('v1.2 四段階観測研究','v1.2 four-stage observation study')),
 github('research-v1.8-dynamic-observation/README'+suffix+'.md',t('v1.8研究・再現','v1.8 research and reproduction')),
 github('research-v1.9-adaptive-forest/README'+suffix+'.md',t('v1.9研究・再現','v1.9 research and reproduction')),
 github('REPRODUCTION.md',t('本体の再現手順','Core reproduction')),
 github('RELEASE-VALIDATION.ja.md',t('v1.0公開検証','v1.0 release verification')),
 github('research-v1.1-canopy/README'+suffix+'.md',t('v1.1追加研究・再現','v1.1 research and reproduction')),
 github('research-v1.1-canopy/evidence/RELEASE-VALIDATION.ja.md',t('v1.1公開検証','v1.1 release verification')),
 github('research-v1.1-canopy/evidence/summary.json',t('v1.1計測データ','v1.1 recorded measurements')),
 github('research-v1.1-canopy/TSG-Definitions-2026-12-30.ja.md',t('追加候補定義資料','Candidate definition details')),
 github('RELEASE-CHECKLIST.md',t('公開確認項目','Release checklist')),
 github('LICENSE','MIT License')
])}</ul>
<p class="small">{t('TSGは有限造形のAI支援研究プロトタイプ。植物生理の再現、既存の植物モデル・LOD技術を置き換える学術的新規性は主張しません。','TSG is an AI-assisted finite-geometry research prototype. It does not claim to reproduce plant physiology or replace established plant modeling and LOD research.')}</p>
</section></main>
<footer>{link(G,'GitHub')} · {github('LICENSE','MIT')} · {link(alternate,langtext)} · {t('実描画と概念図を区別しています。','Actual renders are distinguished from conceptual diagrams.')}</footer>
<script src="site.js" defer></script><script src="watch.js" defer></script></body></html>'''
 (P/t('index.html','index.en.html')).write_text(page)

# Presentation layer: preserve original figures, data and anchors.
from presentation import restyle_site
restyle_site(Path(__file__).resolve().parent)
