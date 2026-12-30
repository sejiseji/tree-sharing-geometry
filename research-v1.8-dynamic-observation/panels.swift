import AppKit
let root = URL(fileURLWithPath:FileManager.default.currentDirectoryPath)
func label(_ s:String,_ x:CGFloat,_ y:CGFloat,_ size:CGFloat,_ color:NSColor = .black) {
 (s as NSString).draw(at:NSPoint(x:x,y:y),withAttributes:[.font:NSFont.systemFont(ofSize:size,weight:.medium),.foregroundColor:color])
}
func image(_ p:String,_ x:CGFloat,_ y:CGFloat,_ w:CGFloat,_ h:CGFloat,_ crop:NSRect = .zero){
 let im=NSImage(contentsOf:root.appendingPathComponent(p))!
 NSGraphicsContext.current?.imageInterpolation = .none
 im.draw(in:NSRect(x:x,y:y,width:w,height:h),from:crop,operation:.copy,fraction:1)
}
func canvas(_ name:String,_ h:Int,_ draw:()->Void){
 let im=NSImage(size:NSSize(width:1600,height:h));im.lockFocus();NSColor(calibratedWhite:0.96,alpha:1).setFill();NSBezierPath(rect:NSRect(x:0,y:0,width:1600,height:h)).fill()
 draw();im.unlockFocus();let b=NSBitmapImageRep(data:im.tiffRepresentation!)!
 try! b.representation(using:.png,properties:[:])!.write(to:root.appendingPathComponent("media/"+name))
}
let crop=NSRect(x:205,y:150,width:230,height:110)
canvas("dynamic-observation-ja.png",1040){
 label("生育する森林の観測契約",30,982,38)
 label("48本の実Godot描画。近景を維持し、遠景では葉群を簡略化します。",30,941,25)
 image("results/scale-48/direct-018.png",30,460,750,469)
 image("results/scale-48/selected-018.png",820,460,750,469)
 // Label strips beneath top images.
 label("近距離：直接法",30,417,26)
 label("近距離：自動選択（ほぼ直接法）",820,417,26)
 let paths=["results/scale-48/direct-004.png","results/scale-48/selected-004.png","media/scale-48-004-approx-support.png"]
 let labels=["直接法 813,888葉三角形","代理 333,072葉三角形","水色＝上界、橙＝実差"]
 for i in 0..<3{
  let x=CGFloat(30+520*i)
  image(paths[i],x,131,500,239,crop)
  label(labels[i],x,90,23)
 }
 label("105m・剪定直後（部分拡大）  葉三角形59.1%減、画面差5,925px ≤ 上界12,800px",30,29,24)
}
canvas("dynamic-pruning-ja.png",900){
 label("古い葉群の支持も残さなければならない",30,846,36)
 label("12本・固定視点・固定風位相。葉の時系列差分のみ、木部は非表示。",30,805,24)
 let crops=NSRect(x:185,y:126,width:270,height:154)
 for (j,(a,b,k,txt)) in [(3,4,4,"1回目の剪定（107群除去）"),(7,8,8,"2回目の剪定（104群除去）")].enumerated(){
  let y=CGFloat(j==0 ? 465:85)
  label(txt,30,y+294,25)
  for (i,f) in [String(format:"results/stress/leaf-only-%03d.png",a),String(format:"results/stress/leaf-only-%03d.png",b),String(format:"media/stress-%03d-temporal-support.png",k)].enumerated(){
   let x=CGFloat(30+520*i)
   image(f,x,y,500,285,crops)
   label(["剪定前","剪定後","旧・新支持と実差"][i],x,y-34,22)
  }
 }
 label("水色＝変更された葉群の旧・新支持、橙＝実画像の差。新しい支持だけでは消滅部分を見落とします。",30,18,22)
}
canvas("dynamic-observation-en.png",1040){
 label("Observation contracts for a growing forest",30,982,38)
 label("Native Godot renders of 48 trees. Preserve near detail, simplify distant leaf groups.",30,941,24)
 image("results/scale-48/direct-018.png",30,460,750,469)
 image("results/scale-48/selected-018.png",820,460,750,469)
 label("Near: direct",30,417,26)
 label("Near: adaptive (mostly direct)",820,417,26)
 let paths=["results/scale-48/direct-004.png","results/scale-48/selected-004.png","media/scale-48-004-approx-support.png"]
 let labels=["Direct: 813,888 leaf triangles","Proxy: 333,072 leaf triangles","Cyan: support; orange: actual diff"]
 for i in 0..<3{
  let x=CGFloat(30+520*i);image(paths[i],x,131,500,239,crop);label(labels[i],x,90,22)
 }
 label("105 m, immediately after pruning (detail crop): 59.1% fewer leaf triangles; 5,925 changed pixels ≤ 12,800",30,29,23)
}
canvas("dynamic-pruning-en.png",900){
 label("Why the old leaf support must be included",30,846,36)
 label("12 trees, fixed view and wind phase. Leaf-only temporal differences; wood hidden.",30,805,24)
 let crops=NSRect(x:185,y:126,width:270,height:154)
 for (j,(a,b,k,txt)) in [(3,4,4,"First pruning (107 leaf groups removed)"),(7,8,8,"Second pruning (104 leaf groups removed)")].enumerated(){
  let y=CGFloat(j==0 ? 465:85);label(txt,30,y+294,25)
  for (i,f) in [String(format:"results/stress/leaf-only-%03d.png",a),String(format:"results/stress/leaf-only-%03d.png",b),String(format:"media/stress-%03d-temporal-support.png",k)].enumerated(){
   let x=CGFloat(30+520*i);image(f,x,y,500,285,crops);label(["Before","After","Old + new support and actual diff"][i],x,y-34,22)
  }
 }
 label("Cyan: union of old and new support. Orange: actual image change. New support alone misses deleted geometry.",30,18,21)
}
