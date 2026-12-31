import AppKit
import CoreGraphics
let d = try! Data(contentsOf:URL(fileURLWithPath:"results.json"))
let root=try! JSONSerialization.jsonObject(with:d) as! [String:Any]
let cases=root["cases"] as! [String:[String:Any]]
let width=1500, height=1050
let image=NSBitmapImageRep(bitmapDataPlanes:nil,pixelsWide:width,pixelsHigh:height,bitsPerSample:8,samplesPerPixel:4,hasAlpha:true,isPlanar:false,colorSpaceName:.deviceRGB,bytesPerRow:0,bitsPerPixel:0)!
NSGraphicsContext.saveGraphicsState()
NSGraphicsContext.current=NSGraphicsContext(bitmapImageRep:image)
func hex(_ x:UInt32)->NSColor{NSColor(red:CGFloat((x>>16)&255)/255,green:CGFloat((x>>8)&255)/255,blue:CGFloat(x&255)/255,alpha:1)}
func rect(_ x:CGFloat,_ y:CGFloat,_ w:CGFloat,_ h:CGFloat,_ c:UInt32){hex(c).setFill();NSBezierPath(rect:NSRect(x:x,y:y,width:w,height:h)).fill()}
func text(_ s:String,_ x:CGFloat,_ y:CGFloat,_ size:CGFloat,_ color:UInt32=0x233b35,_ bold:Bool=false){
 let a:[NSAttributedString.Key:Any]=[.font:bold ? NSFont.boldSystemFont(ofSize:size):NSFont.systemFont(ofSize:size),.foregroundColor:hex(color)]
 (s as NSString).draw(at:NSPoint(x:x,y:y),withAttributes:a)
}
func line(_ a:NSPoint,_ b:NSPoint,_ thickness:CGFloat,_ col:UInt32){
 hex(col).setStroke();let p=NSBezierPath();p.lineWidth=thickness;p.lineCapStyle = .round;p.move(to:a);p.line(to:b);p.stroke()
}
func n(_ d:[String:Any],_ k:String)->Int{d[k] as! Int}
func records(_ q:[String:Any],_ key:String)->[[String:Any]]{q[key] as! [[String:Any]]}
let easy=cases["form1-easy-cut1"]!, finite=cases["form1-finite-cut1"]!
let eh=records(easy,"history"),fh=records(finite,"history")
let selections:[[[String:Any]]]=[
 [eh[0]["pre"] as! [String:Any],eh[8]["post"] as! [String:Any],easy["final"] as! [String:Any]],
 [fh[0]["pre"] as! [String:Any],fh[8]["post"] as! [String:Any],finite["final"] as! [String:Any]]]
let colW:CGFloat=470,rowH:CGFloat=350
var minx=0,maxx=0,miny=0,maxy=0
for row in selections{for q in row{for o in records(q,"wood"){for k in ["start","end"]{
 let a=o[k] as! [Int]; minx=min(minx,a[0]);maxx=max(maxx,a[0]);miny=min(miny,a[1]);maxy=max(maxy,a[1])
}}}}
let scale=min(390/CGFloat(maxx-minx+20), CGFloat(245)/CGFloat(maxy-miny+20))
rect(0,0,1500,1050,0xf2f1e9)
text("G07  |  One clock, two resource regimes",40,984,37,0x233b35,true)
text("Synthetic integer-slot geometry · equal scale · form A · first pruning at tick 1",42,944,23)
let cols=["INITIAL STATE","TICK 9  |  BEFORE RE-CUT","TICK 24  |  AFTER GROWTH"]
for j in 0..<3 {text(cols[j],42+CGFloat(j)*479,904,19,0x435e54,true)}
for row in 0..<2{
 let y=520-CGFloat(row)*365
 for j in 0..<3{
  let x=40+CGFloat(j)*479;rect(x,y,colW,rowH,0xffffff)
  let q=selections[row][j];let wood=records(q,"wood")
  let births=records(q,"births")
  let initialTag=row==0 ? "EASY" : "FINITE"
  text(initialTag+"  ·  tick "+String(n(q,"tick")),x+18,y+315,22,0x304b42,true)
  let xy:([Int])->NSPoint={a in NSPoint(x:x+colW/2+CGFloat(a[0]-(maxx+minx)/2)*scale,y:y+44+CGFloat(a[1]-miny)*scale)}
  for o in wood {
   let i=n(o,"id"), a=xy(o["start"] as! [Int]),b=xy(o["end"] as! [Int])
   let c:UInt32=i<5 ? 0x7b5a43 : ((o["lineage"] as! String)=="prune" ? 0xce765b : 0x467a5e)
   line(a,b,max(2,CGFloat(n(o,"radius"))*scale*2),c)
  }
  for scar in records(q,"scars"){
   let host=wood.first{n($0,"id")==n(scar,"host")}!,p=xy(host["end"] as! [Int])
   hex(0xdca738).setStroke();let r=NSBezierPath(ovalIn:NSRect(x:p.x-8,y:p.y-8,width:16,height:16)); r.lineWidth=3;r.stroke()
  }
  let r7=wood.first{n($0,"id")==7}.map{String(n($0,"radius"))} ?? "–"
  text("Live "+String(wood.count)+"    Births "+String(births.count)+"    New branch r = "+r7,x+17,y+12,19)
 }
}
line(NSPoint(x:54,y:112),NSPoint(x:96,y:112),12,0x7b5a43);text("Initial organ",109,100,22)
line(NSPoint(x:346,y:112),NSPoint(x:388,y:112),12,0x467a5e);text("Routine new growth",401,100,22)
line(NSPoint(x:650,y:112),NSPoint(x:692,y:112),12,0xce765b);text("Near-bud regrowth",705,100,22)
hex(0xdca738).setStroke();let r=NSBezierPath(ovalIn:NSRect(x:1045,y:102,width:20,height:20));r.lineWidth=4;r.stroke();text("Wound face",1075,100,22)
text("EASY: new branch reaches radius threshold 4 at tick 9; nearby bud births again at tick 11.",42,57,23)
text("FINITE: same cut, water=3 and carbon=4 per tick; new branch radius 2 at tick 24, not yet cuttable.",42,22,22)
NSGraphicsContext.restoreGraphicsState()
try! image.representation(using:.png,properties:[:])!.write(to:URL(fileURLWithPath:"comparison.png"))
