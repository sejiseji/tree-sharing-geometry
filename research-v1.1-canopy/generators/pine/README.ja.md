# クロマツ（Pinus thunbergii）粗密試作
2026-12-30、独自のゲーム用造形。自然植物の再現・植物生理のモデルではありません。
参考：Smithsonian Gardensの収蔵個体記録（https://gardens.si.edu/collections/explore/object/ofeo-sg_2011-0050A ）、Oregon State Universityの植物カタログ（https://landscapeplants.oregonstate.edu/plants/pinus-thunbergii ）、University of Florida IFAS Extensionの樹種解説（https://ask.ifas.ufl.edu/publication/ST480 ）。成木の不均一で水平に広がる枝、暗緑色で2本一組の針葉、枝先の集中を参照。モデルは約10.14mの比較的疎な庭園/海岸のクロマツ風。針葉はゲーム画面の視認性を考慮し、原寸より断面を太くした立体メッシュ。

## 比較条件
80の枝局所群、各7枝先とその枝軸に沿う70束を生成（5600束、うち560末端束固定）。1束＝7対の14針葉。7頂点×14枚の立体針葉である。幹枝と表面根は共通の1メッシュ。authoredのみ各枝の先端を保ち、内部の束を2帯に集約する。全ID・群・tipフラグ・色・トポロジ・束内形状・頂点数同一、内部束は平行移動のみと検査。枝局所群をまたがない。作成時の小数点5桁丸め誤差を許容し、末端座標は完全同一。

通常配置の実Blender: base.png。粗密配置: authored.png。両方とも同じカメラ・光源・木質部。生成の枝方向は人工的制御であり、より自然なクロマツの形態には軸の先細り・枝の角度や生育途中の複雑度について追加比較が必要。LODおよびGPU負荷は共通ランナー担当、未検証。

再現：`python3 generate.py`、`blender -b -P render.py`。

疎密の数的確認（束重心・枝局所群内）：平均最近接距離 0.05235→0.03060m、0.1m格子の占有セル数（各群合計）3600→2771、移動最大0.18878m。葉数変更なし。
Far LODは7対のうち各対1本を、元の針葉の開始位置と先端を維持する十字の薄い三角形2枚に変換。1束140三角形→14三角形、束ごとに同じIDを維持。見た目とGPU性能の評価は共通ランナーに委ねる。
