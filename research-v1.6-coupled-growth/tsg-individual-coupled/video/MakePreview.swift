import Foundation
import CoreGraphics
import ImageIO
import UniformTypeIdentifiers
let folder=URL(fileURLWithPath:CommandLine.arguments[1]);let rows=try JSONSerialization.jsonObject(with:Data(contentsOf:folder.appendingPathComponent("frame-manifest.json"))) as! [[String:Any]]
let width=320,height=384
func frame(_ r:[String:Any])->CGImage{
 let u=folder.appendingPathComponent("frames").appendingPathComponent(r["file"] as! String)
 let im=CGImageSourceCreateImageAtIndex(CGImageSourceCreateWithURL(u as CFURL,nil)!,0,nil)!
 let c=CGContext(data:nil,width:width,height:height,bitsPerComponent:8,bytesPerRow:width*4,space:CGColorSpace(name:CGColorSpace.sRGB)!,bitmapInfo:CGImageAlphaInfo.noneSkipLast.rawValue|CGBitmapInfo.byteOrder32Big.rawValue)!
 c.interpolationQuality = .high;c.draw(im,in:CGRect(x:0,y:0,width:width,height:height));return c.makeImage()!
}
let destination=CGImageDestinationCreateWithURL(folder.appendingPathComponent("growth-pruning-preview.gif") as CFURL,UTType.gif.identifier as CFString,rows.count,nil)!
CGImageDestinationSetProperties(destination,[kCGImagePropertyGIFDictionary:[kCGImagePropertyGIFLoopCount:0]] as CFDictionary)
for row in rows{
 let delay=Double(row["repeat"] as! Int)/30
 CGImageDestinationAddImage(destination,frame(row),[kCGImagePropertyGIFDictionary:[kCGImagePropertyGIFDelayTime:delay,kCGImagePropertyGIFUnclampedDelayTime:delay]] as CFDictionary)
}
assert(CGImageDestinationFinalize(destination))
let src=CGImageSourceCreateWithURL(folder.appendingPathComponent("growth-pruning-preview.gif") as CFURL,nil)!
assert(CGImageSourceGetCount(src)==rows.count)
print("GIF",CGImageSourceGetCount(src),"frames, 320x384",try Data(contentsOf:folder.appendingPathComponent("growth-pruning-preview.gif")).count,"bytes")
