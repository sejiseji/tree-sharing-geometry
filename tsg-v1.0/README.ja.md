# 樹形共有幾何（Tree Sharing Geometry; TSG）v1.0
AI支援による有限・離散の3D樹形造形研究。地上の枝と地下の根を同じ共有幾何構造で扱う。未公開研究版。

## 1. 観測契約・適用範囲
- 有限順序付き根付き木。幹と根を長さ0の根冠接続点（collar）へ接続する。
- 節は側（地上/地下/接続点）、整数局所変位、y軸周りの90度単位回転、正の半径、年齢ラベル、順序付き子の列を持つ。座標1単位はデモでは0.2 Godot単位、半径は別の表示係数0.052。物理単位の校正なし。
- 位置・姿勢を p, k とした親に対して子の局所回転 a と変位 d を合成し、k' = (k+a) mod 4, p' = p + R(k')d とする。地上辺の両端は y≥0、地下辺の両端は y≤0。接続点以外の零長辺、側の不正接続、親より太い子は拒否。深さ64、子32、展開10万節、局所座標絶対値100万以内。
- ここでの厳密性は整数骨格の一致のみ。自己交差、木材強度、根の支持力や水輸送、根冠の生物学的妥当性までは保証しない。

## 2. 演算体系
### 2.1 部分樹形共有（Subtree Sharing; STS）
局所属性と子レコードIDの順序列をキーとし、完全一致するレコードをインターンする（DAG）。各出現は経路として保持し、位置・回転は展開で復元する。絶対座標は共有キーに含めない。半径・年齢は共有キーに含むため、個別の太さや年齢が異なる場合は別代表となる。IDは同一bank内でのみ意味を持つ。到達代表数は保存量・バイト数や処理時間ではない。インターンは既存DAG圧縮と関連する。

### 2.2 条件付き成長共有（Conditional Growth Sharing; CGS）
葉や根の末端を芽として扱い、信号0なら要求0、1〜3なら2、4〜8なら4。実行前に根端の湿潤信号の和 S を供給量とし、末端群を根・枝の順序で交互に訪問する。各要求 d に割当 g=2 floor(min(S,d)/2)、残量 S←S−g。割当0なら不変、2なら1本、4なら2本の局所辺を追加する。親の年齢ラベルは飽和加算、子の太さは max(1,floor(r/2))。地上側は上向き、地下側は下向きの汎用芽生成規則。キーは現在の局所属性・割当・信号。完全一致の場合だけ規則の結果を再利用する。共有後に各出現へ個別配置する。外部場は x<0 と x≥0 の2区分。供給・利用・残量を集計し、利用+未使用=総供給。これは無次元の予算配分であり、水分と炭素を物理的に置換するモデルではない。根も枝も資源を消費するが、葉から根への炭素供給や水の輸送抵抗は未実装。根が同じ位置へ重複すれば同じ水源を二重計上し得るため、有限の共有水分場での競合は対象外。規則の実行は直接法・メモ化で等価だが、計測では同等か直接法が優勢となる条件もある。

### 2.3 局所経路分離・再結合（Path-Copy Sharing; PCS）
出現経路を選択し、対象を削除または置換。共有レコードは不変のまま、経路上の祖先だけを再インターンする。他の部分木IDを保持。候補全体を検査し、失敗時は新規レコードをロールバックする。復元した部分木が過去のものと一致すれば同じIDへ戻る。全体検証は省いていない。削除後の兄弟索引は詰めるため、経路は永続的な個体IDではない。古いbankを保持すると未到達レコードも残るため、到達数を実RAM使用量と見なさない。

## 3. 三次元造形
桜・クロマツ風・シダレヤナギ風の3プロファイル。樹冠の広がり、段構造、垂下する枝、根系の深さと横幅に違いを持たせた。各プロファイルについて元骨格、汎用成長2回、枝と根の局所剪定の9状態を出力。Godot上で樹種、葉/骨格、状態を切替できる。葉・花は低ポリゴンの装飾形状で、生物学的な種・葉・花の同定用途ではない。枝と根は個別の円柱と接続球の重なりで描画する（連続した閉多様体メッシュではない）。複数の位置の接触や枝のめり込み、各段階の滑らかな補間等は今後の検査項目。Rustの出力をGodotが読む方式で、動的なGDExtensionやオンライン成長・描画最適化は未実装。静的サンプルの切替。

## 4. 検証・反証
- Rust 19テスト（debug/release）、Lean 19補題（抽象的な座標・資源収支・局所編集。Rust実装の完全形式検証ではない）。
- 深さ0〜12の対称人工樹形で、直接骨格とDAG展開を照合。最大16,383節・51到達レコード。両側・回転・分岐を含む。数値は構造レコード数のみ。
- 405の成長環境条件で直接法とメモ化の結果と収支を照合。異なる水分・光の条件で同一骨格から異なる成長結果となる負例、全乾燥で変化なし、予算範囲外や地面を跨ぐ不正辺を拒否。
- 独立Pythonで9状態の2,564非接続点辺、6成長収支、6剪定を再計算。実装とは別の算術で90度回転と局所辺の合成を確認。Godot Mac実機のボタン操作による12枚の画面収録。
- benchmark.tsv（M4 Proの一計測、20回の中央値、μs単位）：8,191節の人工例で直接展開251μs、既存共有展開250μs、共有構築441μs。成長直接1,002μs、メモ化998μsでほぼ同等。他条件は共有が遅い。ルール評価4,096→16に減っても全体の複製・展開・検査コストを消せない。速度優位の主張はしない。
- 未検査: 物理測定、学術的新規性、写実性、長期樹木成長、地面の衝突、任意角、枝の融合、森の競合、GPU/RAM/フレームレート、Windows/Linux/Web/mobile。

## 5. 再現
Rust stable、Lean 4.19、Python 3、Godot 4.8（Macで検査）。
```sh
python3 reproduce.py
python3 reproduce.py --render  # ネイティブGUIで12枚の画面を撮る
godot --path game
```
他OSでの起動は未確認。必要なら PATH または GODOT を設定。再現は生成されたCSVと局所構造/収支を検査し、Godotの画像ハッシュ一致はGPU差があるため要求しない。各樹形の生物学的妥当性や実ゲーム組込は今後の課題。

## 6. 関連研究
実装の独自性を主張するものではなく、先行研究との比較を継続する。
- Prusinkiewicz et al., Visual Models of Plants Interacting with Their Environment (1996): https://www.algorithmicbotany.org/papers/enviro.sig96.html
- Runions, Lane, Prusinkiewicz, Modeling Trees with a Space Colonization Algorithm (2007): https://www.algorithmicbotany.org/papers/colonization.egwnp2007.html
- Deussen et al., Realistic Modeling and Rendering of Plant Ecosystems (1998): https://algorithmicbotany.org/papers/ecosys.sig98.html
- Godin and Ferraro, Quantifying the degree of self-nestedness of trees (2010): https://algorithmicbotany.org/papers/selfnest.cbb2010.html
- Algorithmic height compression of unordered trees (2016): https://doi.org/10.1016/j.jtbi.2015.10.030
- Real-time Generation of Procedural Forests: https://pubs.cs.uct.ac.za/id/eprint/941/
- 形状の定性的な参照: https://plants.ces.ncsu.edu/plants/prunus-kanzan/ ; https://plants.ces.ncsu.edu/plants/pinus-thunbergii/ ; https://plants.ces.ncsu.edu/plants/salix-babylonica/ 。根の寸法・生理校正には利用していない。
