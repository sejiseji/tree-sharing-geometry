import Foundation
import CoreGraphics
import ImageIO
import UniformTypeIdentifiers
let root=URL(fileURLWithPath:CommandLine.arguments[1]), out=URL(fileURLWithPath:CommandLine.arguments[2])
let names=["broad","open","lean"], ticks=[0,3,6,10,15,20,25,30], w=810,h=235
let dst=CGImageDestinationCreateWithURL(out as CFURL,UTType.gif.identifier as CFString,ticks.count,nil)!
CGImageDestinationSetProperties(dst,[kCGImagePropertyGIFDictionary:[kCGImagePropertyGIFLoopCount:0]] as CFDictionary)
for t in ticks {
 let c=CGContext(data:nil,width:w,height:h,bitsPerComponent:8,bytesPerRow:w*4,space:CGColorSpace(name:CGColorSpace.sRGB)!,bitmapInfo:CGImageAlphaInfo.noneSkipLast.rawValue|CGBitmapInfo.byteOrder32Big.rawValue)!
 c.interpolationQuality = .high
 for (i,name) in names.enumerated() {
  let path=root.appendingPathComponent(String(format:"%@-%02d.png",name,t))
  let img=CGImageSourceCreateImageAtIndex(CGImageSourceCreateWithURL(path as CFURL,nil)!,0,nil)!
  c.draw(img,in:CGRect(x:i*270,y:0,width:270,height:h))
 }
 let delay=t==30 ? 1.1 : 0.65
 CGImageDestinationAddImage(dst,c.makeImage()!,[kCGImagePropertyGIFDictionary:[kCGImagePropertyGIFDelayTime:delay,kCGImagePropertyGIFUnclampedDelayTime:delay]] as CFDictionary)
}
precondition(CGImageDestinationFinalize(dst))
let src=CGImageSourceCreateWithURL(out as CFURL,nil)!;precondition(CGImageSourceGetCount(src)==ticks.count)
print("Actual 3-tree renders:",ticks.count,"frames. Bytes",try Data(contentsOf:out).count)
