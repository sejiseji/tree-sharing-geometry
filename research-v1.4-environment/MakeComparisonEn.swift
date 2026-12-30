import Foundation
import AppKit
import CoreGraphics
let root=URL(fileURLWithPath:CommandLine.arguments[1])
let W=1440,H=1450
let bg=NSColor(calibratedRed:0.96,green:0.965,blue:0.95,alpha:1)
let ink=NSColor(calibratedRed:0.11,green:0.2,blue:0.16,alpha:1)
let green=NSColor(calibratedRed:0.16,green:0.38,blue:0.28,alpha:1)
let muted=NSColor(calibratedRed:0.3,green:0.34,blue:0.31,alpha:1)
let bitmap=NSBitmapImageRep(bitmapDataPlanes:nil,pixelsWide:W,pixelsHigh:H,bitsPerSample:8,samplesPerPixel:4,hasAlpha:true,isPlanar:false,colorSpaceName:.deviceRGB,bytesPerRow:W*4,bitsPerPixel:32)!
NSGraphicsContext.saveGraphicsState()
NSGraphicsContext.current=NSGraphicsContext(bitmapImageRep:bitmap)!
func box(_ x:Int,_ y:Int,_ w:Int,_ h:Int,_ c:NSColor){c.setFill();NSBezierPath(rect:NSRect(x:x,y:H-y-h,width:w,height:h)).fill()}
func text(_ s:String,_ x:Int,_ y:Int,_ w:Int,_ h:Int,_ sz:CGFloat,_ c:NSColor=ink,_ weight:NSFont.Weight = .regular,_ align:NSTextAlignment = .left){
 let p=NSMutableParagraphStyle();p.alignment=align
 (s as NSString).draw(in:NSRect(x:x,y:H-y-h,width:w,height:h),withAttributes:[.font:NSFont.systemFont(ofSize:sz,weight:weight),.foregroundColor:c,.paragraphStyle:p])
}
func image(_ name:String,_ x:Int,_ y:Int,_ w:Int,_ h:Int){
 let im=NSImage(contentsOf:root.appendingPathComponent(name+".png"))!
 var r=NSRect(origin:.zero,size:im.size);let cg=im.cgImage(forProposedRect:&r,context:nil,hints:nil)!
 let ctx=NSGraphicsContext.current!.cgContext;ctx.interpolationQuality = .high;ctx.draw(cg,in:CGRect(x:x,y:H-y-h,width:w,height:h))
}
let data=try JSONSerialization.jsonObject(with:Data(contentsOf:root.appendingPathComponent("results.json"))) as! [String:[String:Any]]
box(0,0,W,H,bg)
text("Foliage response to adjacent trees",55,32,1330,84,50,ink,.bold)
text("U06 extension / actual renders; wood, leaf counts and fixed tips retained",55,116,1330,67,27,muted)
text("Before",55,205,655,60,39,green,.semibold,.center)
text("After",730,205,655,60,39,green,.semibold,.center)
for (i,spec) in ["camphor","ginkgo"].enumerated(){
 let y=266+i*530
 box(55,y,1330,500,.white)
 image(spec+"-base",55,y,655,464)
 image(spec+"-adapted",730,y,655,464)
 let q=data[spec]!["crowd"] as! [String:Any], b=q["before"] as! [Int],a=q["after"] as! [Int]
 let s = i==0 ? "Camphor" : "Ginkgo"
 text("\(s) • 3D cell pairs \(b[0]) → \(a[0])",65,y+469,650,45,27,green,.semibold)
 text("Projected pairs \(b[1]) → \(a[1])",730,y+469,655,45,27,ink,.medium)
}
box(55,1350,1330,3,muted)
text("Pairs in 0.5 m cells are a proxy, not physical illumination or leaf collisions. Same camera; actual renders.",55,1363,1330,72,27,muted)
NSGraphicsContext.restoreGraphicsState()
let out=bitmap.representation(using:.png,properties:[:])!
try out.write(to:root.appendingPathComponent("comparison-en.png"))
print("comparison",W,H,out.count)
