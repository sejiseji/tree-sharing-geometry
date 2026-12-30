import Foundation
import AppKit
import CoreGraphics
let root=URL(fileURLWithPath:CommandLine.arguments[1]);let out=root.appendingPathComponent("media")
let W=1800
let ink=NSColor(calibratedRed:0.10,green:0.18,blue:0.15,alpha:1),muted=NSColor(calibratedRed:0.28,green:0.36,blue:0.32,alpha:1),green=NSColor(calibratedRed:0.13,green:0.35,blue:0.25,alpha:1),paper=NSColor(calibratedRed:0.96,green:0.967,blue:0.948,alpha:1),pale=NSColor(calibratedRed:0.88,green:0.925,blue:0.885,alpha:1),rust=NSColor(calibratedRed:0.64,green:0.30,blue:0.16,alpha:1)
func panel(_ H:Int,_ name:String,_ body:(_ box:(Int,Int,Int,Int,NSColor)->Void,_ text:(String,Int,Int,Int,Int,CGFloat,NSColor,NSFont.Weight,NSTextAlignment)->Void,_ picture:(String,Int,Int,Int,Int)->Void)->Void){
 let b=NSBitmapImageRep(bitmapDataPlanes:nil,pixelsWide:W,pixelsHigh:H,bitsPerSample:8,samplesPerPixel:4,hasAlpha:true,isPlanar:false,colorSpaceName:.deviceRGB,bytesPerRow:W*4,bitsPerPixel:32)!
 NSGraphicsContext.saveGraphicsState();NSGraphicsContext.current=NSGraphicsContext(bitmapImageRep:b)!
 func box(_ x:Int,_ y:Int,_ w:Int,_ h:Int,_ c:NSColor){c.setFill();NSBezierPath(rect:NSRect(x:x,y:H-y-h,width:w,height:h)).fill()}
 func text(_ s:String,_ x:Int,_ y:Int,_ w:Int,_ h:Int,_ sz:CGFloat,_ c:NSColor,_ weight:NSFont.Weight,_ align:NSTextAlignment){
  let p=NSMutableParagraphStyle();p.alignment=align
  (s as NSString).draw(in:NSRect(x:x,y:H-y-h,width:w,height:h),withAttributes:[.font:NSFont.systemFont(ofSize:sz,weight:weight),.foregroundColor:c,.paragraphStyle:p])
 }
 func picture(_ name:String,_ x:Int,_ y:Int,_ w:Int,_ h:Int){
  let im=NSImage(contentsOf:out.appendingPathComponent(name+".png"))!
  var r=NSRect(origin:.zero,size:im.size);let cg=im.cgImage(forProposedRect:&r,context:nil,hints:nil)!
  let ctx=NSGraphicsContext.current!.cgContext;ctx.interpolationQuality = .high;ctx.draw(cg,in:CGRect(x:x,y:H-y-h,width:w,height:h))
 }
 box(0,0,W,H,paper);body(box,text,picture);NSGraphicsContext.restoreGraphicsState()
 try! b.representation(using:.jpeg,properties:[.compressionFactor:0.91])!.write(to:out.appendingPathComponent(name+".jpg"))
}
panel(1240,"coupled-growth-en"){box,text,picture in
 text("Root drought affects crown and trunk growth",55,28,1690,86,53,ink,.bold,.left)
 text("Water: root → trunk → crown / carbon: reverse / one-tick transit • actual renders at tick 96",55,120,1690,60,28,muted,.regular,.left)
 text("Normal",55,188,835,58,38,green,.semibold,.center)
 text("Central soil drought",910,188,835,58,38,rust,.semibold,.center)
 picture("normal-96",55,250,835,557);picture("stress-96",910,250,835,557)
 for (i,v) in [("Root stages",3653,393),("Crown stages",26422,1831),("Radial stages",60,0)].enumerated(){
  let y=835+i*86;let w=450
  text(v.0,55,y,350,54,33,ink,.medium,.left)
  box(405,y+9,w,30,pale);box(405,y+9,w,30,green);text(String(v.1),865,y,140,48,29,green,.semibold,.right)
  box(1050,y+9,w,30,pale);box(1050,y+9,Int(Double(w)*Double(v.2)/Double(v.1)),30,rust);text(String(v.2),1510,y,235,48,29,rust,.semibold,.right)
 }
 text("Drought ticks 24–99. First maturity: 192 normal, 195 drought. Abstract stages, not measurements of real plants.",55,1121,1690,86,28,muted,.regular,.left)
}
panel(1090,"coupled-pruning-en"){box,text,picture in
 text("New branches grow after pruning",55,30,1690,85,65,ink,.bold,.left)
 text("Middle tree at matched camera / pruning at tick 205; new stable organ IDs",55,120,1690,60,34,muted,.regular,.left)
 let entries=[("Before 204","isolated-normal-204"),("Cut 205","isolated-normal-205"),("Drought 235","isolated-stress-235"),("Regrown 317","isolated-stress-317")]
 for (i,e) in entries.enumerated(){let x=55+i*427;text(e.0,x,190,410,60,34,green,.semibold,.center);picture(e.1,x,250,410,492)}
 box(55,768,1690,180,pale)
 text("84 woody organs, 438 leaves removed → 141 organs, 647 new leaves",78,785,1644,60,34,green,.bold,.center)
 text("Regrowth stages at tick 235: 1,572 normal / 15 drought + shade",78,846,1644,54,31,ink,.medium,.center)
 text("Normal completion: 272; drought and shade: 317. Pruning preserves retained positions, materials and roots.",55,976,1690,88,27,muted,.regular,.left)
}
