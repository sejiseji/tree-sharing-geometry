import Foundation
import AppKit
import CoreGraphics
let root=URL(fileURLWithPath:CommandLine.arguments[1]);let out=root.appendingPathComponent("media")
try FileManager.default.createDirectory(at:out,withIntermediateDirectories:true)
let W=1800
let ink=NSColor(calibratedRed:0.10,green:0.18,blue:0.15,alpha:1), muted=NSColor(calibratedRed:0.28,green:0.36,blue:0.32,alpha:1), green=NSColor(calibratedRed:0.13,green:0.35,blue:0.25,alpha:1), paper=NSColor(calibratedRed:0.96,green:0.967,blue:0.948,alpha:1), pale=NSColor(calibratedRed:0.88,green:0.925,blue:0.885,alpha:1)
func panel(_ H:Int,_ name:String,_ body:(_ box:(Int,Int,Int,Int,NSColor)->Void,_ text:(String,Int,Int,Int,Int,CGFloat,NSColor,NSFont.Weight,NSTextAlignment)->Void,_ picture:(String,Int,Int,Int,Int)->Void)->Void){
 let b=NSBitmapImageRep(bitmapDataPlanes:nil,pixelsWide:W,pixelsHigh:H,bitsPerSample:8,samplesPerPixel:4,hasAlpha:true,isPlanar:false,colorSpaceName:.deviceRGB,bytesPerRow:W*4,bitsPerPixel:32)!
 NSGraphicsContext.saveGraphicsState();NSGraphicsContext.current=NSGraphicsContext(bitmapImageRep:b)!
 func box(_ x:Int,_ y:Int,_ w:Int,_ h:Int,_ c:NSColor){c.setFill();NSBezierPath(rect:NSRect(x:x,y:H-y-h,width:w,height:h)).fill()}
 func text(_ s:String,_ x:Int,_ y:Int,_ w:Int,_ h:Int,_ sz:CGFloat,_ c:NSColor,_ weight:NSFont.Weight,_ align:NSTextAlignment){
  let p=NSMutableParagraphStyle();p.alignment=align
  (s as NSString).draw(in:NSRect(x:x,y:H-y-h,width:w,height:h),withAttributes:[.font:NSFont.systemFont(ofSize:sz,weight:weight),.foregroundColor:c,.paragraphStyle:p])
 }
 func picture(_ name:String,_ x:Int,_ y:Int,_ w:Int,_ h:Int){
  let im=NSImage(contentsOf:root.appendingPathComponent(name+".png"))!
  var r=NSRect(origin:.zero,size:im.size);let cg=im.cgImage(forProposedRect:&r,context:nil,hints:nil)!
  let ctx=NSGraphicsContext.current!.cgContext;ctx.interpolationQuality = .high;ctx.draw(cg,in:CGRect(x:x,y:H-y-h,width:w,height:h))
 }
 box(0,0,W,H,paper);body(box,text,picture);NSGraphicsContext.restoreGraphicsState()
 try! b.representation(using:.jpeg,properties:[.compressionFactor:0.90])!.write(to:out.appendingPathComponent(name+".jpg"))
}
for ja in [true,false]{
 let L=ja ? "ja":"en";func t(_ a:String,_ b:String)->String{ja ? a:b}
 panel(1540,"environment-"+L){box,text,picture in
  text(t("異なる3個体が、同じ環境に応答する","Three distinct trees respond to a shared environment"),55,26,1690,90,ja ? 61:54,ink,.bold,.left)
  text(t("NES 近隣環境契約 / 光・空間・土壌の有限モデル","NES / finite light, space and soil model"),55,119,1690,60,34,muted,.regular,.left)
  for (i,mode) in ["baseline","responsive"].enumerated(){
   let x=55+i*855
   text(i==0 ? t("独立生成（応答前）","Independent generation (before)"):t("近隣環境に応答","Neighborhood response"),x,185,835,65,36,green,.semibold,.center)
   picture("results/grove-"+mode+"/grove-front",x,248,835,557)
   picture("results/grove-"+mode+"/root-close",x,820,835,366)
  }
  box(55,1210,1690,150,pale)
  text(t("葉の混在セル  35 → 9       根の混在セル  17 → 10","Mixed leaf cells: 35 → 9     Mixed root cells: 17 → 10"),80,1220,1640,68,ja ? 46:43,green,.bold,.center)
  text(t("同じ葉数になるまで無作為に間引いた200回の比較：33〜35セル","200 random thinning controls at matching leaf counts: 33–35 mixed leaf cells"),80,1290,1640,56,33,ink,.medium,.center)
  text(t("枝の方向・長さ、葉密度、幹径・傾き、根の伸長方向を同じ環境スナップショットから調整。","Branch direction/length, leaf density, trunk radius/tilt and root growth respond to the same snapshot."),55,1380,1690,65,31,ink,.regular,.left)
  text(t("1m格子の混在セル数は代理指標。衝突・実受光量・植物生理の改善を証明するものではありません。","Mixed 1 m cells are a proxy, not proof of collision avoidance, physical illumination or plant physiology."),55,1460,1690,64,28,muted,.regular,.left)
 }
 panel(1590,"growth-"+L){box,text,picture in
  text(t("個体ごとの成長履歴と環境変化","Individual growth under changing conditions"),55,28,1690,85,ja ? 62:60,ink,.bold,.left)
  text(t("POGS 段階器官成長共有 / 同じ成熟ガイドと同じ初期状態","POGS / identical mature guides and starting states in both scenarios"),55,120,1690,56,34,muted,.regular,.left)
  let entries=[(t("52ステップ：通常条件","Tick 52: normal"),"normal-growth-52"),(t("52ステップ：乾燥あり","Tick 52: drought"),"growth-52"),(t("36ステップ：乾燥あり","Tick 36: drought"),"growth-36"),(t("145ステップ：成熟","Tick 145: mature"),"growth-145")]
  for (i,e) in entries.enumerated(){
   let x=55+(i%2)*855,y=190+(i/2)*590
   text(e.0,x,y,835,50,34,green,.semibold,.center)
   picture("../tsg-individual-growth/results/"+e.1,x+17,y+52,800,533)
  }
  box(55,1370,1690,125,pale)
  text(t("通常117 → 乾燥145ステップで成熟","Maturity: 117 normal → 145 drought ticks"),80,1378,1640,56,44,green,.bold,.center)
  text(t("52時点の中央木の根：通常2,945段階 / 乾燥447段階","Middle tree root stages at tick 52: 2,945 normal / 447 drought"),80,1432,1640,52,32,ink,.medium,.center)
  text(t("乾燥は12〜43ステップ、中央付近の土壌セル。固定成熟ガイドに沿う抽象成長モデルで、冠と根の供給経路は独立。","Dry soil in central cells at ticks 12–43. Fixed-guide growth model; crown and root allowances are independent."),55,1515,1690,65,27,muted,.regular,.left)
 }
}
