import Foundation
import CoreGraphics
import ImageIO
import UniformTypeIdentifiers
let folder = URL(fileURLWithPath: CommandLine.arguments[1])
let out = URL(fileURLWithPath: CommandLine.arguments[2])
let ticks = [20,45,65,89,90,101,125,139,140,160,180]
let delays = [0.55,0.55,0.55,0.8,0.65,0.45,0.5,0.8,0.65,0.5,1.2]
let width = 540, height = 360
let dest = CGImageDestinationCreateWithURL(out as CFURL, UTType.gif.identifier as CFString,ticks.count,nil)!
CGImageDestinationSetProperties(dest,[kCGImagePropertyGIFDictionary:[kCGImagePropertyGIFLoopCount:0]] as CFDictionary)
for (i,t) in ticks.enumerated() {
 let u=folder.appendingPathComponent("stress-\(t).png")
 let im=CGImageSourceCreateImageAtIndex(CGImageSourceCreateWithURL(u as CFURL,nil)!,0,nil)!
 let c=CGContext(data:nil,width:width,height:height,bitsPerComponent:8,bytesPerRow:width*4,space:CGColorSpace(name:CGColorSpace.sRGB)!,bitmapInfo:CGImageAlphaInfo.noneSkipLast.rawValue|CGBitmapInfo.byteOrder32Big.rawValue)!
 c.interpolationQuality = .high;c.draw(im,in:CGRect(x:0,y:0,width:width,height:height))
 CGImageDestinationAddImage(dest,c.makeImage()!,[kCGImagePropertyGIFDictionary:[kCGImagePropertyGIFDelayTime:delays[i],kCGImagePropertyGIFUnclampedDelayTime:delays[i]]] as CFDictionary)
}
assert(CGImageDestinationFinalize(dest))
let src=CGImageSourceCreateWithURL(out as CFURL,nil)!
assert(CGImageSourceGetCount(src)==ticks.count)
print("GIF frames:",ticks.count,"seconds:",delays.reduce(0,+),"bytes:",try Data(contentsOf:out).count)
