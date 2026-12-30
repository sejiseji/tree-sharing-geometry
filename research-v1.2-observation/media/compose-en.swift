import Foundation
import CoreGraphics
import CoreText
import ImageIO
let a=CommandLine.arguments
let root=URL(fileURLWithPath:a[1]), out=URL(fileURLWithPath:a[2])
let rows=try JSONSerialization.jsonObject(with:Data(contentsOf:root.appendingPathComponent("cedar/runtime.json"))) as! [[String:Any]]
let plan=try JSONSerialization.jsonObject(with:Data(contentsOf:root.appendingPathComponent("plan.json"))) as! [[String:Any]]
let space=CGColorSpace(name:CGColorSpace.sRGB)!
func img(_ n:String)->CGImage {
 let path=root.appendingPathComponent("cedar/"+n)
 return CGImageSourceCreateImageAtIndex(CGImageSourceCreateWithURL(path as CFURL,nil)!,0,nil)!
}
func text(_ ctx:CGContext,_ s:String,_ x:Int,_ y:Int,_ sz:CGFloat,_ c:CGColor){
 let attrs=[kCTFontAttributeName:CTFontCreateWithName("HiraginoSans-W5" as CFString,sz,nil),kCTForegroundColorAttributeName:c] as CFDictionary
 let line=CTLineCreateWithAttributedString(CFAttributedStringCreate(nil,s as CFString,attrs)!)
 ctx.textPosition=CGPoint(x:x,y:y);CTLineDraw(line,ctx)
}
func save(_ im:CGImage,_ url:URL){
 let d=CGImageDestinationCreateWithURL(url as CFURL,"public.png" as CFString,1,nil)!
 CGImageDestinationAddImage(d,im,nil);assert(CGImageDestinationFinalize(d))
}
let ink=CGColor(srgbRed:0.93,green:0.95,blue:0.96,alpha:1),muted=CGColor(srgbRed:0.72,green:0.8,blue:0.83,alpha:1)
let stages=["L0 Full","L1 Leaf LOD","L2 Hybrid crown","L3 Sparse foliage"]
for i in 0..<49 {
 let ctx=CGContext(data:nil,width:1440,height:820,bitsPerComponent:8,bytesPerRow:0,space:space,bitmapInfo:CGImageAlphaInfo.noneSkipLast.rawValue)!
 ctx.setFillColor(CGColor(srgbRed:0.07,green:0.11,blue:0.15,alpha:1));ctx.fill(CGRect(x:0,y:0,width:1440,height:820));ctx.interpolationQuality = .high
 let level=rows[i]["level"] as! Int, tris=rows[i]["triangles"] as! Int, dist=plan[i]["d"] as! Double
 let srcA=img(String(format:"c-%03d-0.png",i)),srcB=img(String(format:"r-%03d.png",i))
 let side=min(720,max(48,Int(14000.0/dist)))
 let crop=CGRect(x:(720-side)/2,y:(720-side)/2,width:side,height:side)
 for (x,im) in [(12,srcA),(728,srcB)]{
  ctx.interpolationQuality = .none
  ctx.draw(im.cropping(to:crop)!,in:CGRect(x:x,y:153,width:510,height:510))
  ctx.interpolationQuality = .high
  ctx.draw(im,in:CGRect(x:x+520,y:488,width:180,height:180))
  text(ctx,"Actual view",x+520,455,22,muted)
  text(ctx,"Center crop (enlarged)",x,116,22,muted)
 }
 text(ctx,"Direct rendering (cedar)",18,773,28,ink)
 text(ctx,"Adaptive: "+stages[level],738,773,28,ink)
 text(ctx,String(format:"Camera %.1f m · same wind %.2f s",dist,rows[i]["wind"] as! Double),18,50,25,muted)
 text(ctx,"Leaf triangles: 579,488 → "+tris.formatted(),738,50,25,muted)
 text(ctx,"Certified finite camera path; unseen observations revert to full geometry.",18,16,21,muted)
 let im=ctx.makeImage()!
 save(im,out.appendingPathComponent(String(format:"frame_%04d.png",i)))
}
