import AppKit
let d=URL(fileURLWithPath:FileManager.default.currentDirectoryPath)
let a=try! JSONSerialization.jsonObject(with:Data(contentsOf:d.appendingPathComponent("media/summary.json"))) as! [String:Any]
func obj(_ v:Any)->[String:Any]{v as! [String:Any]}
func n(_ v:Any?)->Double{(v as! NSNumber).doubleValue}
func f(_ n:Double)->String{String(format:"%.0f",n)}
func mib(_ n:Double)->String{String(format:"%.1f",n/1048576)}
func label(_ s:String,_ x:CGFloat,_ y:CGFloat,_ font:CGFloat,_ color:NSColor = .black){
 (s as NSString).draw(at:NSPoint(x:x,y:y),withAttributes:[.font:NSFont.systemFont(ofSize:font,weight:.medium),.foregroundColor:color])
}
func rect(_ x:CGFloat,_ y:CGFloat,_ w:CGFloat,_ h:CGFloat,_ c:NSColor){c.setFill();NSBezierPath(rect:NSRect(x:x,y:y,width:w,height:h)).fill()}
func image(_ path:String,_ x:CGFloat,_ y:CGFloat,_ w:CGFloat,_ h:CGFloat,_ crop:NSRect = .zero){
 let im=NSImage(contentsOf:d.appendingPathComponent(path))!;NSGraphicsContext.current?.imageInterpolation = .none
 im.draw(in:NSRect(x:x,y:y,width:w,height:h),from:crop,operation:.copy,fraction:1)
}
func canvas(_ name:String,_ height:Int,_ draw:()->Void){
 let im=NSImage(size:NSSize(width:1600,height:height));im.lockFocus()
 rect(0,0,1600,CGFloat(height),NSColor(calibratedWhite:0.97,alpha:1));draw();im.unlockFocus()
 let b=NSBitmapImageRep(data:im.tiffRepresentation!)!
 try! b.representation(using:.png,properties:[:])!.write(to:d.appendingPathComponent("media/"+name))
}
let w=obj(a["wide"]!),stress=obj(w["stress"]!),forest=obj(w["scale-48"]!)
let cols=[NSColor(calibratedRed:0.23,green:0.44,blue:0.60,alpha:1),NSColor(calibratedRed:0.80,green:0.46,blue:0.20,alpha:1),NSColor(calibratedRed:0.30,green:0.57,blue:0.36,alpha:1)]
func graph(_ c:[String:Any],_ keys:[String],_ labels:[String],_ x:CGFloat,_ top:CGFloat,_ width:CGFloat){
 let mx=n(obj(forest["counts"]!)["cert_score"])*1.03
 for (i,k) in keys.enumerated(){
  let y=top-CGFloat(i*90)
  label(labels[i],x,y+40,23)
  var start=x
  for (j,key) in ["_setup_total","_cpu_total","_gpu_total"].enumerated(){
   let span=CGFloat(n(c[k+key])/mx)*width;rect(start,y+7,span,28,cols[j]);start+=span
  }
  label(f(n(c[k+"_score"]))+" ms",start+10,y+7,23)
 }
}
func draw(_ en:Bool){
 let title=en ? "Forest-wide adaptive rendering" : "森林全体の描画方式を自律選択"
 label(title,30,938,42)
 label(en ? "Fresh camera trajectory • actual Godot measurements • 9 episodes per forest" : "新規カメラ経路・Godot実測・各森林9場面",30,892,26)
 let legends=en ? ["Setup","Render CPU","GPU"] : ["構築・再判定","描画CPU","GPU"]
 for i in 0..<3{rect(CGFloat(30+i*235),836,23,23,cols[i]);label(legends[i],CGFloat(60+i*235),833,23)}
 let sc=obj(stress["counts"]!),fc=obj(forest["counts"]!)
 label(en ? "12 trees" : "12本",30,785,31)
 label(en ? "48 trees (common scale)" : "48本（共通目盛）",820,785,31)
 graph(sc,["direct","cert","auto"],en ? ["Direct","Always certified","Adaptive (64 MiB)"] : ["直接法","常時認証","自動（64MiB優先）"],30,712,630)
 graph(fc,["direct","cert","auto","auto-fast"],en ? ["Direct","Always certified","Adaptive (64 MiB)","Adaptive (128 MiB)"] : ["直接法","常時認証","自動（64MiB優先）","自動（128MiB優先）"],820,712,630)
 let rows=forest["rows"] as! [[String:Any]]
 let r=obj(rows[4]["strategies"]!),dr=obj(r["direct"]!),ar=obj(r["auto"]!)
 let short=obj(obj(obj(a["short"]!)["scale-48"]!)["counts"]!)
 label((en ? "Two 8-frame scenes: 64 MiB proxy " : "短い8フレーム×2場面：64MiB優先は代理 ")+f(n(short["auto_score"]))+(en ? " ms; 128 MiB direct " : " ms ／ 128MiB優先は直接 ")+f(n(short["auto-fast_score"]))+" ms",30,395,23)
 rect(30,262,1540,116,NSColor(calibratedWhite:0.91,alpha:1))
 label(en ? "48 trees, distant view, end-of-episode memory" : "48本・遠景・測定終了時のメモリ",48,339,25)
 label((en ? "Logical leaf buffer: " : "論理葉頂点データ：")+mib(n(dr["logical"]))+" → "+mib(n(ar["logical"]))+" MiB  (64MiB)",48,303,25)
 label((en ? "Reported engine buffers: " : "Godot報告のバッファ：")+mib(n(dr["buffers"]))+" → "+mib(n(ar["buffers"]))+" MiB",48,268,25)
 label(en ? "Resource score = setup + sum of measured render CPU and GPU times." : "費用指標＝構築・再判定時間＋描画CPUとGPU時間の合計。",30,204,25)
 label(en ? "CPU/GPU overlap, so this is not elapsed time or FPS. Memory limits are logical preferences." : "CPU/GPUは並行動作するため実経過時間・FPSとは別。メモリ上限は論理データ量の優先条件。",30,164,23)
 label(en ? "Unsupported or unstable view → direct. The 5% screen support budget applies before performance." : "非対応・不安定視点は直接描画。画面支持5%の許容条件を最優先。",30,120,23)
 label(en ? "End-of-episode screenshots and all reported samples are included in the research archive." : "各場面の実描画と全計測サンプルを研究資料に収録。",30,74,22)
}
canvas("adaptive-performance-ja.png",1000){draw(false)}
canvas("adaptive-performance-en.png",1000){draw(true)}
let rows=forest["rows"] as! [[String:Any]]
let r=obj(rows[2]["strategies"]!),dr=obj(r["direct"]!),ar=obj(r["auto"]!)
func drawImages(_ en:Bool){
 label(en ? "Detail when near, sharing when distant" : "近くでは精細に、離れたところは共有",30,978,39)
 label(en ? "48 individual trees, actual Godot images; common wind and seasonal color uniforms" : "個別生育した48本・Godot実画面・風と季節色は共通パラメータ",30,936,25)
 image("final/scale-48/auto/frame-07.png",30,443,750,469)
 image("wide/scale-48/direct/frame-02.png",820,443,750,469)
 label(en ? "Near view: direct (autumn)" : "近景：直接法（秋色）",30,405,24)
 label(en ? "Medium view: full detail" : "中距離：直接法",820,405,24)
 let crop=NSRect(x:240,y:160,width:160,height:90)
 image("wide/scale-48/direct/frame-02.png",30,50,480,270,crop)
 image("wide/scale-48/auto/frame-02.png",540,50,480,270,crop)
 label(en ? "Direct (detail crop)" : "直接法・部分拡大",30,18,23)
 label(en ? "Adaptive (detail crop)" : "自動選択・部分拡大",540,18,23)
 label(en ? "Leaf triangles" : "葉三角形",1060,280,26)
 label(f(n(dr["triangles"]))+" → "+f(n(ar["triangles"])),1060,235,31)
 label(en ? "Actual changed pixels" : "実差画素",1060,170,24)
 label(f(n(ar["pixel_diff"]))+" ≤ "+f(n(ar["bound"])),1060,133,26)
 label(en ? "At the same pose and phase." : "視点・風位相は同じ。",1060,66,23)
}
canvas("adaptive-forest-ja.png",1040){drawImages(false)}
canvas("adaptive-forest-en.png",1040){drawImages(true)}
