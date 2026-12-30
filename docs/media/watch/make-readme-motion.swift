// Reproducible animated README excerpt from the existing caption-free Godot video.
// swift make-readme-motion.swift comparison-clean.mp4 readme-motion.gif
import Foundation
import AVFoundation
import CoreGraphics
import ImageIO
import UniformTypeIdentifiers
let args=CommandLine.arguments
guard args.count == 3 else { fatalError("input MP4 and output GIF required") }
let asset=AVURLAsset(url:URL(fileURLWithPath:args[1]))
let gen=AVAssetImageGenerator(asset:asset)
gen.appliesPreferredTrackTransform=true
gen.requestedTimeToleranceBefore = .zero
gen.requestedTimeToleranceAfter = .zero
let tile=180, gap=4, frames=16
let w=tile*4+gap*3, h=tile*2+gap
let space=CGColorSpace(name:CGColorSpace.sRGB)!
let dst=CGImageDestinationCreateWithURL(URL(fileURLWithPath:args[2]) as CFURL,UTType.gif.identifier as CFString,frames,nil)!
CGImageDestinationSetProperties(dst,[kCGImagePropertyGIFDictionary:[kCGImagePropertyGIFLoopCount:0]] as CFDictionary)
for i in 0..<frames {
 let ctx=CGContext(data:nil,width:w,height:h,bitsPerComponent:8,bytesPerRow:0,space:space,bitmapInfo:CGImageAlphaInfo.noneSkipLast.rawValue)!
 ctx.setFillColor(CGColor(srgbRed:0.07,green:0.11,blue:0.15,alpha:1));ctx.fill(CGRect(x:0,y:0,width:w,height:h))
 ctx.interpolationQuality = .high
 for species in 0..<4 {
  // Source chapters begin at 0, 3, 6, 9 s; sample the same local wind time.
  let frame=species*60+4+i*3
  let im=try gen.copyCGImage(at:CMTime(value:Int64(frame),timescale:20),actualTime:nil)
  guard im.width==1080,im.height==1440 else {fatalError("unexpected input dimensions")}
  let full=im.cropping(to:CGRect(x:42,y:205,width:484,height:484))!
  let patch=im.cropping(to:CGRect(x:554,y:750,width:484,height:484))!
  let x=species*(tile+gap)
  ctx.draw(full,in:CGRect(x:x,y:tile+gap,width:tile,height:tile))
  ctx.draw(patch,in:CGRect(x:x,y:0,width:tile,height:tile))
 }
 let im=ctx.makeImage()!
 let props=[kCGImagePropertyGIFDictionary:[kCGImagePropertyGIFDelayTime:0.15,kCGImagePropertyGIFUnclampedDelayTime:0.15]]
 CGImageDestinationAddImage(dst,im,props as CFDictionary)
}
guard CGImageDestinationFinalize(dst) else {fatalError("GIF encode")}
let source=CGImageSourceCreateWithURL(URL(fileURLWithPath:args[2]) as CFURL,nil)!
guard CGImageSourceGetCount(source)==frames else {fatalError("incorrect frame count")}
print("GIF: \(w)x\(h), \(frames) frames, 2.4 s, infinite loop")
