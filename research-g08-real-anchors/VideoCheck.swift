import Foundation
import AVFoundation
let asset=AVURLAsset(url:URL(fileURLWithPath:"G08-Recut.mp4"))
let d=CMTimeGetSeconds(asset.duration)
precondition(abs(d-11.766667)<0.06)
precondition(asset.tracks(withMediaType:.video).count==1 && asset.tracks(withMediaType:.audio).isEmpty)
let g=AVAssetImageGenerator(asset:asset)
for t in [0.1,4.8,6.2,8.2,11.2]{
 let im=try g.copyCGImage(at:CMTime(seconds:t,preferredTimescale:600),actualTime:nil);precondition(im.width==720&&im.height==680)
}
print("DECODE PASS",d,"720×680, silent, 5 time samples")
