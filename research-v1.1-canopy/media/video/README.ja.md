# TSG V03 比較映像

楠・松・銀杏・杉の粗密配置を27mの同じカメラ・世界位置・風位相から、全形状、葉LOD、混合切り抜き、不透明＋切り抜きパッチの4方式で比較。各樹種120フレーム×4方式、合計1,920枚をGodot実描画。0–3秒楠、3–6秒松、6–9秒銀杏、9–13.5秒杉。1080×1440、20fps、13.5秒、無音H.264。全1920枚の対象が中央440×440pxの切出しに収まることを検査済み。四段階自動選択の実演ではない。数値は既往の計測であり、杉のGPU値は別条件の65m・16本・M4 Pro・影なし。iPhone実機再生未検証。

## 再現
先に拡張ルートの reproduce.py で新しい出力フォルダへ4樹種の資産を生成する。その出力フォルダを ASSETS に指定し、VIDEO は新規フォルダを指定する。MacのGodot、Swift/AVFoundationが必要。GODOT環境変数で実行ファイル指定可能。

```sh
python3 capture.py --assets "$ASSETS" --work "$VIDEO"
swiftc -module-cache-path "$VIDEO/swift-cache" compose.swift -o "$VIDEO/compose"
"$VIDEO/compose" "$VIDEO" en
"$VIDEO/compose" "$VIDEO" ja
"$VIDEO/compose" "$VIDEO" clean
# Blender付属Python（OpenImageIO, NumPy）で全フレームの切出し範囲を監査。
# --renderで作ったASSETSを第2引数に渡すと元の40位相とも比較する。
python3.11 verify.py "$VIDEO" "$ASSETS"
python3.11 verify_video.py "$VIDEO"
```

capture-audit.json は公開候補作成時の実描画監査。capture.py は元のゲーム・資産、旧実験を変更せず、隔離コピーの試験用入口を差し替える。構成画像とMP4は実描画を比較用に編集したもの。
