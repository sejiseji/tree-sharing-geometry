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
let names=["A  横に茂る木","B  縦に伸びる木","C  偏りのある木"]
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
panel(1390,"individual-comparison-ja"){box,text,picture in
 text("同じ生成規則、異なる樹形",55,32,1690,90,66,ink,.bold,.left)
 text("樹形共有幾何 / 同一の広葉樹モデルから生成した3個体  •  同一縮尺の実描画",55,124,1690,60,34,muted,.regular,.left)
 picture("individual-canopies",55,205,1690,866)
 for i in 0...2{
  let x=55+i*570;let p=params[i]
  box(x,1087,550,232,.white)
  text(names[i],x+20,1101,510,47,37,green,.semibold,.left)
  text("樹高  "+f(num(p,"height"))+"m    幹径  "+f2(num(p,"trunk_diameter"))+"m",x+20,1152,510,45,31,ink,.medium,.left)
  text("主枝  "+int(p,"main_branches")+"本    葉  "+int(p,"leaf_count")+"枚",x+20,1195,510,45,32,ink,.regular,.left)
  text("葉群幅(X)  "+f(num(p,"crown_width"))+"m",x+20,1238,510,43,31,muted,.regular,.left)
 }
 text("※ 同一個体の変形コピーではなく、枝の生成・幹径・葉密度・根の伸長を個別指定。実物との定量比較は未実施。",55,1331,1690,48,28,muted,.regular,.left)
}
panel(1460,"individual-structure-ja"){box,text,picture in
 text("形状を共有するのではなく、構造を共有する",55,30,1690,95,58,ink,.bold,.left)
 text("葉を非表示にして幹・枝・根を比較  •  同一縮尺の実描画",55,125,1690,60,34,muted,.regular,.left)
 picture("individual-skeletons",55,200,1690,866)
 for i in 0...2{
  let x=55+i*570;let r=roots[i];box(x,1082,550,147,.white)
  text(names[i],x+20,1094,510,44,34,green,.semibold,.left)
  text("根の水平最大半径  "+f(num(r,"max_horizontal_radius_m"))+"m",x+20,1139,510,40,29,ink,.regular,.left)
  text("最大地下深度  "+f(-num(r,"minimum_z_m"))+"m",x+20,1179,510,40,29,ink,.regular,.left)
 }
 box(55,1247,1690,150,pale)
 text("25,628 器官 → 接続型 14種類",78,1261,1644,57,44,green,.bold,.center)
 text("頂点位置・接続先・材質は個体ごとに保持。共有復元後の9メッシュが元の入力と完全一致。",78,1320,1644,57,32,ink,.medium,.center)
 text("幾何の頂点・面・属性配列を照合。型の共通化は同じ形状への置換ではありません。",55,1410,1690,43,29,muted,.regular,.left)
}
