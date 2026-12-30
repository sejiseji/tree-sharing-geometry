import Foundation
import AppKit
import CoreGraphics
let root=URL(fileURLWithPath:CommandLine.arguments[1])
let output=root.appendingPathComponent("media/extension")
let summary = try JSONSerialization.jsonObject(with:Data(contentsOf:root.appendingPathComponent("evidence/summary.json"))) as! [String:[String:Any]]
let bg=NSColor(calibratedRed:0.955,green:0.960,blue:0.938,alpha:1)
let ink=NSColor(calibratedRed:0.105,green:0.18,blue:0.15,alpha:1)
let green=NSColor(calibratedRed:0.13,green:0.36,blue:0.26,alpha:1)
let orange=NSColor(calibratedRed:0.65,green:0.26,blue:0.12,alpha:1)
let muted=NSColor(calibratedRed:0.29,green:0.36,blue:0.33,alpha:1)
let pale=NSColor(calibratedRed:0.89,green:0.92,blue:0.86,alpha:1)
let white=NSColor.white
let sky=NSColor(calibratedRed:163/255,green:196/255,blue:232/255,alpha:1)
let W=1440
var H=0
var canvas:NSBitmapImageRep!
func start(_ height:Int){H=height;canvas=NSBitmapImageRep(bitmapDataPlanes:nil,pixelsWide:W,pixelsHigh:H,bitsPerSample:8,samplesPerPixel:4,hasAlpha:true,isPlanar:false,colorSpaceName:.deviceRGB,bytesPerRow:W*4,bitsPerPixel:32)!;NSGraphicsContext.saveGraphicsState();NSGraphicsContext.current=NSGraphicsContext(bitmapImageRep:canvas)!;bg.setFill();NSBezierPath(rect:NSRect(x:0,y:0,width:W,height:H)).fill()}
func box(_ x:Int,_ y:Int,_ w:Int,_ h:Int,_ fill:NSColor){fill.setFill();NSBezierPath(rect:NSRect(x:x,y:H-y-h,width:w,height:h)).fill()}
func txt(_ s:String,_ x:Int,_ y:Int,_ w:Int,_ h:Int,_ size:CGFloat,_ color:NSColor=ink,_ weight:NSFont.Weight = .regular,_ align:NSTextAlignment = .left){
 let p=NSMutableParagraphStyle();p.alignment=align;p.lineBreakMode = .byWordWrapping
 let a:[NSAttributedString.Key:Any]=[.font:NSFont.systemFont(ofSize:size,weight:weight),.foregroundColor:color,.paragraphStyle:p]
 (s as NSString).draw(in:NSRect(x:x,y:H-y-h,width:w,height:h),withAttributes:a)
}
func read(_ url:URL)->CGImage{
 let im=NSImage(contentsOf:url)!;var r=NSRect(origin:.zero,size:im.size);return im.cgImage(forProposedRect:&r,context:nil,hints:nil)!
}
func render(_ im:CGImage,_ x:Int,_ y:Int,_ w:Int,_ h:Int,_ crop:CGRect?=nil){
 let pix=crop.flatMap{im.cropping(to:$0)} ?? im
 let g=NSGraphicsContext.current!.cgContext;g.interpolationQuality = .none
 g.draw(pix,in:CGRect(x:x,y:H-y-h,width:w,height:h))
}
func close(_ name:String){NSGraphicsContext.restoreGraphicsState();let data=canvas.representation(using:.png,properties:[:])!;try! data.write(to:output.appendingPathComponent(name+".png"));print(name,W,H,data.count)}
func footer(_ s:String,_ y:Int){box(60,y-12,W-120,2,muted);txt(s,60,y+6,W-120,90,29,muted)}
let mosaic=read(root.appendingPathComponent("media/raw-comparison-four.png"))
let namesJA=["楠","松","銀杏","杉"], namesEN=["Camphor","Pine","Ginkgo","Cedar"]
let keys=["camphor","pine","ginkgo","cedar"]
func tile(_ row:Int,_ col:Int,_ x:Int,_ y:Int,_ size:Int){render(mosaic,x,y,size,size,CGRect(x:col*340,y:row*340,width:340,height:340))}
func headline(_ title:String,_ sub:String){txt(title,60,42,1320,86,64,ink,.bold);txt(sub,60,134,1320,90,32,muted)}
func species(_ ja:Bool){
 start(1750)
 headline(ja ? "葉群の粗密と描画方式" : "Foliage density and rendering", ja ? "4樹種のGodot実描画 / 同一28m・視点・位相" : "Four species • Godot renders • same 28 m, view and wind phase")
 let headers=ja ? ["通常・精細","粗密・精細","粗密・葉LOD","粗密・混合"] : ["Base / full","Density / full","Density / leaf LOD","Density / hybrid"]
 let sub=ja ? ["比較基準","配置のみ変更","実葉を簡略化","不透明＋切り抜き"] : ["Reference","Placement only","Simplified leaves","Opaque + cutout"]
 let x0=162,sz=302,gap=5,y0=265
 for i in 0..<4 {let x=x0+i*(sz+gap);txt(headers[i],x,210,sz,40,31,green,.semibold,.center);txt(sub[i],x,248,sz,37,24,muted,.regular,.center)}
 for row in 0..<4{
  let y=y0+25+row*320
  txt((ja ? namesJA:namesEN)[row],40,y+115,118,74,ja ? 38:24,ink,.semibold,.center)
  for col in 0..<4{tile(row,col,x0+col*(sz+gap),y,sz)}
 }
 footer(ja ? "拡大表示（樹種ごとに同じ範囲）。通常→粗密は葉／小枝数・形・枝先を保持。混合の採否は実測で判断。" : "Cropped and enlarged per species. Density placement preserves record count, shape and fixed tips. Hybrid adoption depends on measured results.",1606)
 close(ja ? "01-species-ja":"01-species-en")
}
func stages(_ ja:Bool){
 start(1720)
 headline(ja ? "距離に応じた4段階の構想" : "Four distance-dependent stages",ja ? "固定距離でなく、投影サイズ・画角・空隙・実測費用で選択" : "Selection depends on projected size, FOV, gaps and measured cost—not fixed distance.")
 let title=ja ? ["L0  至近：精細形状","L1  近：葉の簡略化","L2  中：葉群の混合","L3  遠：樹冠を縮約"] : ["L0  Close: detailed geometry","L1  Near: simplified leaves","L2  Mid: cluster hybrid","L3  Far: reduced crown"]
 let body=ja ? ["実葉・小枝の形状を保持\n全体・群・葉先の風","個別の葉形と先端を保持\n全体・群の風を中心に","不透明＋切り抜き、またはL1\n先端と空隙を維持できる条件で","さらに低い詳細度・群の省略\n主に共通の風を使う候補"] : ["Preserve leaves and twigs\nGlobal, cluster and tip wind","Keep individual leaf shapes and tips\nMainly global and cluster wind","Opaque + cutout, or retain L1\nOnly where tips and gaps remain","Reduce detail or omit clusters\nCandidate: mainly global wind"]
 let status=ja ? ["実描画","実描画","実描画・試験候補","構想図 / 未実装"] : ["Actual render","Actual render","Actual render • candidate","Concept only / not implemented"]
 for row in 0..<4 {
  let y=230+row*340;box(60,y,1320,315,row==3 ? pale:white)
  if row<3 {tile(3,row+1,80,y+10,295)} else {
   // schematic silhouette, intentionally not a synthesized rendered tree
   box(80,y+10,295,295,sky)
   let tri=NSBezierPath();tri.move(to:NSPoint(x:228,y:H-(y+27)));tri.line(to:NSPoint(x:106,y:H-(y+266)));tri.line(to:NSPoint(x:350,y:H-(y+266)));tri.close();green.setFill();tri.fill()
   box(220,y+255,16,33,muted)
  }
  txt(title[row],410,y+34,920,65,42,ink,.semibold)
  txt(body[row],410,y+107,920,122,34,muted)
  txt(status[row],410,y+252,920,46,30,row==3 ? orange:green,.semibold)
 }
 footer(ja ? "L3および新4段階の統合・自動選択・連続切替は未実装・未検証。L0〜L2は杉の実描画（28m拡大）。" : "L3, integrated four-stage selection and continuous switching are not implemented or validated. L0–L2: actual cedar renders, 28 m enlarged.",1610)
 close(ja ? "02-stages-ja":"02-stages-en")
}
func evidence(_ ja:Bool){
 start(1550)
 headline(ja ? "杉は有望。全樹種には未適用。" : "Cedar is promising, not universal.",ja ? "Godot 4.8 Mobile Metal / M4 Pro・16本・影なし / GPU時間" : "Godot 4.8 Mobile Metal • M4 Pro • 16 trees • shadows off • GPU time")
 let cedar=summary["cedar"]!,gpu=cedar["gpu_ms"] as! [String:[Double]],tr=cedar["triangles"] as! [String:[String:Int]]
 let full=tr["Auth"]!["Far"]!,patch=tr["Auth"]!["patch"]!,far=gpu["FarAuth:False"]!,mix=gpu["PatchAuth:False"]!
 box(60,225,1320,300,white);tile(3,2,70,235,270);tile(3,3,350,235,270)
 txt(ja ? "杉：葉LOD → 混合" : "Cedar: leaf LOD → hybrid",650,245,680,50,40,green,.semibold)
 txt(String(format:"%.3f–%.3f → %.3f–%.3f ms",far[0],far[1],mix[0],mix[1]),650,311,690,58,36,ink,.bold)
 txt(ja ? "葉三角形 \(full.formatted()) → \(patch.formatted())" : "Foliage triangles \(full.formatted()) → \(patch.formatted())",650,390,690,46,32,ink,.medium)
 txt(ja ? "56.2%減 / GPU約1.7–1.8倍" : "56.2% fewer / ~1.7–1.8× GPU",650,448,690,50,34,green,.semibold)
 let failures=[0,1]
 for (i,row) in failures.enumerated(){
  let y=560+i*365
  box(60,y,1320,354,white)
  // Use exact canopy crop of existing, paired 28 m thumbnails: original render pixels enlarged.
  let crop=CGRect(x:2*340+16,y:row*340+10,width:308,height:216)
  let crop2=CGRect(x:3*340+16,y:row*340+10,width:308,height:216)
  render(mosaic,80,y+51,420,295,crop)
  render(mosaic,510,y+51,420,295,crop2)
  txt(ja ? "葉LOD":"Leaf LOD",80,y+12,420,40,28,muted,.medium,.center)
  txt(ja ? "混合":"Hybrid",510,y+12,420,40,28,muted,.medium,.center)
  let stat=summary[keys[row]]!["motion"] as! [String: [String:Double]]
  if row==0{
    txt(ja ? "楠：空抜けを塞ぐ" : "Camphor: lost gaps",950,y+26,405,55,33,orange,.semibold)
    txt(String(format:"%.2f%%",stat["PatchAuth"]!["sky_lost_mean"]!*100),950,y+98,405,70,57,ink,.bold)
    txt(ja ? "精細形状の空隙を混合で塞いだ平均割合" : "Mean of full-detail gaps blocked by hybrid",950,y+192,405,120,31,muted)
  } else {
    txt(ja ? "松：針葉が失われる" : "Pine: needle loss",950,y+26,405,55,33,orange,.semibold)
    txt(String(format:"%.1f%%",stat["PatchAuth"]!["leaf_opened_mean"]!*100),950,y+98,405,70,57,ink,.bold)
    txt(ja ? "精細形状の葉領域を混合で失った平均割合" : "Mean of full-detail foliage area lost by hybrid",950,y+192,405,120,31,muted)
  }
 }
 footer(ja ? "画像は28m静止実描画の拡大。杉の時間は2反復中央値の範囲。楠・松の率は約27mの40連続フレーム平均。FPSではない。" : "Images: enlarged 28 m static renders. Cedar: range of two GPU medians. Camphor/pine: mean over 40 frames around 27 m. Not FPS.",1330)
 close(ja ? "03-evidence-ja":"03-evidence-en")
}
for ja in [true,false]{species(ja);stages(ja);evidence(ja)}
