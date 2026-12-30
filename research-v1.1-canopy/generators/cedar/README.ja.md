# 杉（Cryptomeria japonica）樹冠粗密 形態試作

## 参照
大学・公的機関の公開形態記述を参考に、単幹、赤茶色の樹皮、細長い円錐樹冠、斜上する枝とやや下垂する小枝、螺旋配置の錐状針葉を生成した。
- Oregon State University, Landscape Plants: https://landscapeplants.oregonstate.edu/plants/cryptomeria-japonica
- University of Florida IFAS, ENH376/ST217: https://ask.ifas.ufl.edu/publication/ST217
- World Agroforestry, species profile: https://apps.worldagroforestry.org/treedb2/speciesprofile.php?Spid=1775
- USDA Forest Service, Common Forest Trees of Hawaii: https://www3.ctahr.hawaii.edu/gsp/doc/Forestry/Little_Skolmen_CFT/CFT_Cryptomeria_japonica.pdf

写真・メッシュ・外部素材は取り込んでいない。形態参考の造形であり実物の計測モデルではない。針葉のサイズ・幅は遠くからも読めるよう誇張したため、実物の針葉寸法、植物生理については主張しない。各foliage recordは単一の葉でなく実ジオメトリの終端小枝（sprig）で、中心の軸と六つの二次軸に56枚の細い錐状葉を螺旋状に配置。LODは同一sprig内の七つの簡略不透明形状で、実写との同等性は未検証。

通常配置と粗密調整配置は、同一幹・枝・葉モデルを共有し、軸上の非端部sprigだけを剛体平行移動する。枝先は完全固定。小枝の向き、葉群の体積/サイズ、ID、三角形数、色は変更しない。近隣木・成長・光量・GPU性能は本比較で計測しない。

## 再現
```sh
blender -b -t 5 --python generate.py
python3 verify.py
```
2枚の実Blender描画は同じカメラ・光源。model.json は Blender Z-up、wood.colors は面単位、foliage records に色とLODを付加。audit.json の数値は保存済JSONを読み直す独立監査に基づく。
