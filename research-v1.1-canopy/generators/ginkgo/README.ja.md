# 銀杏（Ginkgo biloba）粗密研究試作
ゲーム向けに秋季の銀杏の幹と枝を作り、扇形で中央切欠きのある葉を3D造形した。短枝上の配置を変えて粗密を形成するが、同じ幹・枝、各葉の面・色・サイズ・IDを使い、枝先890葉は完全に固定する。65の枝局所clusterに分け、原則7短枝中3短枝へ中間葉の基部を移す。基部は既存短枝の中心線上に置く。生育史・生物学的再現、正確な葉寸法や実物理の一致は未検証。葉サイズは表示を見やすくするため誇張している。

## 参照一次資料
- [Arnold Arboretum 植物分類用標本](https://arboretum.harvard.edu/wp-content/uploads/2020/07/Plant-Evolution-Stations-activity-5.pdf#page=2) — 扇形の二裂葉、二又の葉脈、短枝の葉のまとまり。
- [Arnold Arboretum, Gymnosperms 5](https://arboretum.harvard.edu/wp-content/uploads/2020/08/2013-70-4-beyond-pine-cones-an-introduction-to-gymnosperms.pdf#page=4) — 発達した枝、成熟個体の広い樹冠と長枝上の二裂葉。
- [Arnold Arboretum, Leaf Shadows on Peters Hill](https://arboretum.harvard.edu/stories/leaf-shadows-on-peters-hill/) — 生体標本で銀杏葉の二裂形状を確認できる。

## 再現
Blender 4.3.2 で `blender -b -t 8 --python generate.py`。 `model.json` が統合入力で、base.png/authored.png は設定一致のBlender実描画。 `python3 verify.py` で独立したschema、移動操作の剛体性、枝先葉固定、粗密指標を確認。LOD葉は扇形の中央切欠き、外輪郭の特徴点、葉柄を維持した頂点サブセット（画素上の品質と性能は統合検証の範囲）。
