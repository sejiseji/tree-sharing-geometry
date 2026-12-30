import Foundation
import CoreGraphics
import CoreText
import ImageIO
import UniformTypeIdentifiers
let args=CommandLine.arguments,root=URL(fileURLWithPath:args[1]),out=URL(fileURLWithPath:args[2])
let lang=args[3]
let W=720,H=800,space=CGColorSpace(name:CGColorSpace.sRGB)!
let dst=CGImageDestinationCreateWithURL(out.appendingPathComponent("phase-"+lang+".gif") as CFURL,UTType.gif.identifier as CFString,10,nil)!
CGImageDestinationSetProperties(dst,[kCGImagePropertyGIFDictionary:[kCGImagePropertyGIFLoopCount:0]] as CFDictionary)
func label(_ ctx:CGContext,_ s:String,_ x:Int,_ y:Int,_ size:CGFloat){
 let attrs=[kCTFontAttributeName:CTFontCreateWithName("HiraginoSans-W5" as CFString,size,nil),kCTForegroundColorAttributeName:CGColor(srgbRed:0.92,green:0.95,blue:0.96,alpha:1)] as CFDictionary
 ctx.textPosition=CGPoint(x:x,y:y);CTLineDraw(CTLineCreateWithAttributedString(CFAttributedStringCreate(nil,s as CFString,attrs)!),ctx)
}
for i in 0..<10 {
 let ctx=CGContext(data:nil,width:W,height:H,bitsPerComponent:8,bytesPerRow:0,space:space,bitmapInfo:CGImageAlphaInfo.noneSkipLast.rawValue)!
 ctx.setFillColor(CGColor(srgbRed:0.07,green:0.11,blue:0.15,alpha:1));ctx.fill(CGRect(x:0,y:0,width:W,height:H))
 label(ctx,lang=="ja" ? "直接シェーダー":"Direct shader",20,768,22)
 label(ctx,lang=="ja" ? "複素位相共有":"Complex phase",376,768,22)
 for (row,sp) in ["camphor","cedar"].enumerated(){
  for (col,mode) in ["direct","complex"].enumerated(){
   let file=root.appendingPathComponent(sp+"/"+String(format:"%@-0-%02d.png",mode,i*2))
   let img=CGImageSourceCreateImageAtIndex(CGImageSourceCreateWithURL(file as CFURL,nil)!,0,nil)!
   ctx.draw(img.cropping(to:CGRect(x:140,y:140,width:440,height:440))!,in:CGRect(x:20+col*352,y:416-row*372,width:328,height:328))
  }
  label(ctx,lang=="ja" ? (row==0 ? "楠":"杉") : (row==0 ? "Camphor":"Cedar"),20,385-row*372,19)
 }
 let im=ctx.makeImage()!
 CGImageDestinationAddImage(dst,im,[kCGImagePropertyGIFDictionary:[kCGImagePropertyGIFDelayTime:0.133333,kCGImagePropertyGIFUnclampedDelayTime:0.133333]] as CFDictionary)
 if i==5 {
  let p=CGImageDestinationCreateWithURL(out.appendingPathComponent("phase-"+lang+".png") as CFURL,UTType.png.identifier as CFString,1,nil)!
  CGImageDestinationAddImage(p,im,nil);assert(CGImageDestinationFinalize(p))
 }
}
assert(CGImageDestinationFinalize(dst))
let source=CGImageSourceCreateWithURL(out.appendingPathComponent("phase-"+lang+".gif") as CFURL,nil)!
assert(CGImageSourceGetCount(source)==10)
print("PASS",lang,CGImageSourceGetCount(source),"actual frames")
