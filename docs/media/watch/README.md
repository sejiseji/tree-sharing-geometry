# TSG Pages video previews

English, Japanese and caption-free lightweight copies of the original 13.5-second actual Godot comparison:

- [Original English](../../../research-v1.1-canopy/media/video/TSG-canopy-comparison-en.mp4)
- [Original Japanese](../../../research-v1.1-canopy/media/video/TSG-canopy-comparison-ja.mp4)
- [Original caption-free](../../../research-v1.1-canopy/media/video/TSG-canopy-comparison-clean.mp4)
- [Original video production and capture details](../../../research-v1.1-canopy/media/video/README.ja.md)

The originals remain unchanged. The Pages preview uses AVFoundation to transcode only the original silent video: identical 1080×1440 dimensions, 270 frames, 20 fps, 13.5 seconds, H.264/MP4 (avc1), no audio track, 1.5 Mbit/s target and fast-start layout. The poster of each version is a JPEG of frame 10 decoded from its preview. No movement, geometry, labels, audio or cuts were added or changed during this transcode. H.264 preview is lossy.

動画は同じ風位相の4方式の比較で、四段階のオンライン自動切替を実演したものではありません。素材・原版の出典と既往計測条件は上の資料にあります。杉のGPU時間は別の16本・65 m・影なしの測定で、動画の27 mの条件とは異なります。

## Reproduce (macOS, Swift)

Run from repository root:

```sh
swiftc docs/media/watch/encode-light.swift -o /tmp/tsg-watch-encode
for L in ja en clean; do
  /tmp/tsg-watch-encode "research-v1.1-canopy/media/video/TSG-canopy-comparison-$L.mp4" "docs/media/watch/comparison-$L.mp4" 1500000
done
swiftc docs/media/watch/inspect.swift -o /tmp/tsg-watch-inspect
/tmp/tsg-watch-inspect "$PWD" /tmp/tsg-watch-audit
# The Blender-bundled Python 3.11 with OpenImageIO and NumPy:
python3.11 docs/media/watch/verify.py /tmp/tsg-watch-audit
python3 docs/build-site.py
```

The metadata/PTS audit decodes all 270 frames for each original and preview, plus five matched image samples per language for quality checks. The [audit.json](audit.json) records original/preview file SHA-256, file sizes, layout, exact timestamps and decoded sample quality. The Pages copies of the six extension figures are byte-identical to their original files under `research-v1.1-canopy/media/extension/`.

The browser smoke test uses a separate headless Chrome profile, 390×844 and 1280×800 viewport sizes, local static HTTP, and the CDP script `docs/verify-browser.mjs`. Real iPhone/Safari and the public Pages deployment itself have not been verified in this preparation checkout. [Browser results](browser-audit.json) record local observations. No analytics, autoplay, external player scripts or generated audio are used.


## README animated excerpt

`readme-motion.gif` (732×364, 16 frames, 2.4 seconds, continuous loop) rearranges frames from the existing caption-free `comparison-clean.mp4` to display all four species at the same local time. Top row: full geometry. Bottom row: opaque + cutout patch. Each column is cropped from its respective video chapter; no intermediate frames are fabricated. The original video is unchanged. To regenerate on macOS:

```sh
swift make-readme-motion.swift comparison-clean.mp4 readme-motion.gif
```
