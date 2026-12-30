import Foundation
import AppKit
import CoreGraphics
let root=URL(fileURLWithPath:CommandLine.arguments[1])
let W=1800
let ink=NSColor(calibratedRed:0.10,green:0.18,blue:0.15,alpha:1)
let muted=NSColor(calibratedRed:0.28,green:0.36,blue:0.32,alpha:1)
let green=NSColor(calibratedRed:0.13,green:0.35,blue:0.25,alpha:1)
let paper=NSColor(calibratedRed:0.96,green:0.967,blue:0.948,alpha:1)
let pale=NSColor(calibratedRed:0.88,green:0.925,blue:0.885,alpha:1)
func json(_ s:String)->[String:Any]{try! JSONSerialization.jsonObject(with:Data(contentsOf:root.appendingPathComponent(s))) as! [String:Any]}
let names=["A  Broad crown","B  Tall crown","C  Asymmetric crown"]
let params=(0...2).map{json("results/\($0)/shape.json")}
let roots=(0...2).map{json("results/\($0)/verify.json")}
func num(_ d:[String:Any],_ k:String)->Double{(d[k] as! NSNumber).doubleValue}
func f(_ x:Double)->String{String(format:"%.1f",x)}
func f2(_ x:Double)->String{String(format:"%.2f",x)}
func int(_ d:[String:Any],_ k:String)->String{let n=(d[k] as! NSNumber).intValue;return NumberFormatter.localizedString(from:NSNumber(value:n),number:.decimal)}
func panel(_ H:Int,_ name:String,_ body:(_ box:(Int,Int,Int,Int,NSColor)->Void,_ text:(String,Int,Int,Int,Int,CGFloat,NSColor,NSFont.Weight,NSTextAlignment)->Void,_ picture:(String,Int,Int,Int,Int)->Void)->Void){
 let b=NSBitmapImageRep(bitmapDataPlanes:nil,pixelsWide:W,pixelsHigh:H,bitsPerSample:8,samplesPerPixel:4,hasAlpha:true,isPlanar:false,colorSpaceName:.deviceRGB,bytesPerRow:W*4,bitsPerPixel:32)!
 NSGraphicsContext.saveGraphicsState();NSGraphicsContext.current=NSGraphicsContext(bitmapImageRep:b)!
 func box(_ x:Int,_ y:Int,_ w:Int,_ h:Int,_ c:NSColor){c.setFill();NSBezierPath(rect:NSRect(x:x,y:H-y-h,width:w,height:h)).fill()}
 func text(_ s:String,_ x:Int,_ y:Int,_ w:Int,_ h:Int,_ sz:CGFloat,_ c:NSColor,_ weight:NSFont.Weight,_ align:NSTextAlignment){
  let p=NSMutableParagraphStyle();p.alignment=align
  (s as NSString).draw(in:NSRect(x:x,y:H-y-h,width:w,height:h),withAttributes:[.font:NSFont.systemFont(ofSize:sz,weight:weight),.foregroundColor:c,.paragraphStyle:p])
 }
 func picture(_ name:String,_ x:Int,_ y:Int,_ w:Int,_ h:Int){
  let im=NSImage(contentsOf:root.appendingPathComponent("forest/"+name+".png"))!
  var r=NSRect(origin:.zero,size:im.size);let cg=im.cgImage(forProposedRect:&r,context:nil,hints:nil)!
  let ctx=NSGraphicsContext.current!.cgContext;ctx.interpolationQuality = .high;ctx.draw(cg,in:CGRect(x:x,y:H-y-h,width:w,height:h))
 }
 box(0,0,W,H,paper);body(box,text,picture)
 NSGraphicsContext.restoreGraphicsState();try! b.representation(using:.png,properties:[:])!.write(to:root.appendingPathComponent("forest/"+name+".png"))
}
panel(1390,"individual-comparison-en"){box,text,picture in
 text("Same generator, distinct tree forms",55,32,1690,90,60,ink,.bold,.left)
 text("TSG / Three individuals from the same broadleaf generator • same render scale",55,124,1690,60,34,muted,.regular,.left)
 picture("individual-canopies",55,205,1690,866)
 for i in 0...2{
  let x=55+i*570;let p=params[i]
  box(x,1087,550,232,.white)
  text(names[i],x+20,1101,510,47,37,green,.semibold,.left)
  text("Height  "+f(num(p,"height"))+"m   Trunk  "+f2(num(p,"trunk_diameter"))+"m",x+20,1152,510,45,28,ink,.medium,.left)
  text("Branches  "+int(p,"main_branches")+"   Leaves  "+int(p,"leaf_count")+"",x+20,1195,510,45,28,ink,.regular,.left)
  text("Crown width (X)  "+f(num(p,"crown_width"))+"m",x+20,1238,510,43,31,muted,.regular,.left)
 }
 text("Independent branches, radius, foliage density and roots; not scaled copies or measured real specimens.",55,1331,1690,48,28,muted,.regular,.left)
}
panel(1460,"individual-structure-en"){box,text,picture in
 text("Share connectivity, not identical shapes",55,30,1690,95,58,ink,.bold,.left)
 text("Trunks, branches and roots without foliage • same render scale",55,125,1690,60,34,muted,.regular,.left)
 picture("individual-skeletons",55,200,1690,866)
 for i in 0...2{
  let x=55+i*570;let r=roots[i];box(x,1082,550,147,.white)
  text(names[i],x+20,1094,510,44,34,green,.semibold,.left)
  text("Horizontal root reach  "+f(num(r,"max_horizontal_radius_m"))+"m",x+20,1139,510,40,27,ink,.regular,.left)
  text("Maximum root depth  "+f(-num(r,"minimum_z_m"))+"m",x+20,1179,510,40,27,ink,.regular,.left)
 }
 box(55,1247,1690,150,pale)
 text("25,628 organs → 14 connectivity types",78,1261,1644,57,44,green,.bold,.center)
 text("Positions, sockets and material indices remain individual. All 9 decoded meshes exactly match the input.",78,1320,1644,57,29,ink,.medium,.center)
 text("Vertex, face and attribute arrays checked. Shared connectivity does not replace individual geometry.",55,1410,1690,43,29,muted,.regular,.left)
}
