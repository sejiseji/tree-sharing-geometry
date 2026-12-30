import AppKit
import Foundation

let args = CommandLine.arguments
guard args.count == 3 else { fatalError("usage: swift generate.swift <v1.0 repository root> <output directory>") }
let repo = URL(fileURLWithPath: args[1])
let output = URL(fileURLWithPath: args[2])
let W = 1200
var H = 1400
let ink = color("233A32"), muted = color("526357"), forest = color("315F46"), ochre = color("946333"), blue = color("3C6370")
let paper = color("F7F5EE"), card = color("FFFEFA"), border = color("D7DCD2"), graybg = color("ECEFE9"), soilbg = color("F2EAE0"), bluebg = color("E6EEF0")
func color(_ hex:String)->NSColor {
    let v=Int(hex,radix:16)!
    return NSColor(srgbRed:CGFloat((v>>16)&255)/255,green:CGFloat((v>>8)&255)/255,blue:CGFloat(v&255)/255,alpha:1)
}
func r(_ x:CGFloat,_ y:CGFloat,_ w:CGFloat,_ h:CGFloat)->NSRect { NSRect(x:x,y:CGFloat(H)-y-h,width:w,height:h) }
func p(_ x:CGFloat,_ y:CGFloat)->NSPoint { NSPoint(x:x,y:CGFloat(H)-y) }
func fill(_ x:CGFloat,_ y:CGFloat,_ w:CGFloat,_ h:CGFloat,_ c:NSColor,rad:CGFloat=0) {
    c.setFill(); NSBezierPath(roundedRect:r(x,y,w,h),xRadius:rad,yRadius:rad).fill()
}
func box(_ x:CGFloat,_ y:CGFloat,_ w:CGFloat,_ h:CGFloat,_ bg:NSColor=card,stroke:NSColor=border,rad:CGFloat=18,dashed:Bool=false) {
    let path=NSBezierPath(roundedRect:r(x,y,w,h),xRadius:rad,yRadius:rad); bg.setFill();path.fill(); stroke.setStroke();path.lineWidth=2
    if dashed { path.setLineDash([10,9],count:2,phase:0) }; path.stroke()
}
func line(_ a:CGPoint,_ b:CGPoint,_ c:NSColor,width:CGFloat=3,dashed:Bool=false) {
    let z=NSBezierPath(); z.move(to:p(a.x,a.y));z.line(to:p(b.x,b.y));z.lineWidth=width;z.lineCapStyle = .round
    if dashed { z.setLineDash([9,9],count:2,phase:0) };c.setStroke();z.stroke()
}
func arrow(_ x1:CGFloat,_ y1:CGFloat,_ x2:CGFloat,_ y2:CGFloat,_ c:NSColor=forest, width:CGFloat=4) {
    line(CGPoint(x:x1,y:y1),CGPoint(x:x2,y:y2),c,width:width)
    let a=atan2(y2-y1,x2-x1); let u:CGFloat=15
    line(CGPoint(x:x2,y:y2),CGPoint(x:x2-u*cos(a-0.55),y:y2-u*sin(a-0.55)),c,width:width)
    line(CGPoint(x:x2,y:y2),CGPoint(x:x2-u*cos(a+0.55),y:y2-u*sin(a+0.55)),c,width:width)
}
func dot(_ x:CGFloat,_ y:CGFloat,_ radius:CGFloat,_ c:NSColor) { c.setFill(); NSBezierPath(ovalIn:r(x-radius,y-radius,radius*2,radius*2)).fill() }
func label(_ s:String,_ x:CGFloat,_ y:CGFloat,_ maxW:CGFloat,_ size:CGFloat,_ c:NSColor=ink,_ weight:NSFont.Weight = .regular,_ align:NSTextAlignment = .left) {
    var fs=size
    var attrs:[NSAttributedString.Key:Any] = [:]
    var sz=NSSize.zero
    repeat {
        attrs=[.font:NSFont.systemFont(ofSize:fs,weight:weight),.foregroundColor:c]
        sz=(s as NSString).size(withAttributes:attrs)
        if sz.width <= maxW+0.001 { break }
        fs-=1
    } while fs >= 24
    if sz.width>maxW+0.1 || fs < 24 { fatalError("label overflow: \(s) width=\(sz.width), target=\(maxW)") }
    if fs < size { print("fit \(Int(size))→\(Int(fs)): \(s)") }
    let xx = align == .center ? x+(maxW-sz.width)/2 : align == .right ? x+maxW-sz.width : x
    (s as NSString).draw(at: NSPoint(x:xx,y:CGFloat(H)-y-sz.height), withAttributes:attrs)
}
func lines(_ ss:[String],_ x:CGFloat,_ y:CGFloat,_ maxW:CGFloat,_ size:CGFloat,_ c:NSColor=muted,_ step:CGFloat=46,_ weight:NSFont.Weight = .regular) {
    for (i,s) in ss.enumerated(){label(s,x,y+CGFloat(i)*step,maxW,size,c,weight)}
}
func image(_ path:String,_ x:CGFloat,_ y:CGFloat,_ w:CGFloat,_ h:CGFloat,rad:CGFloat=12) {
    let url=repo.appendingPathComponent(path)
    guard let im=NSImage(contentsOf:url) else { fatalError("Missing source: \(path)") }
    NSGraphicsContext.saveGraphicsState()
    NSBezierPath(roundedRect:r(x,y,w,h),xRadius:rad,yRadius:rad).addClip()
    let ratio=min(w/im.size.width,h/im.size.height)
    let dw=im.size.width*ratio, dh=im.size.height*ratio
    im.draw(in:r(x+(w-dw)/2,y+(h-dh)/2,dw,dh),from:.zero,operation:.sourceOver,fraction:1,respectFlipped:false,hints:[.interpolation:NSImageInterpolation.high])
    NSGraphicsContext.restoreGraphicsState()
}
func head(_ title:String,_ subtitle:String,_ section:String) {
    label("TSG  v1.0   /   \(section)",56,34,1088,33,forest,.semibold)
    label(title,56,83,1088,57,ink,.bold)
    label(subtitle,56,155,1088,35,muted)
    line(CGPoint(x:56,y:214),CGPoint(x:1144,y:214),border,width:2)
}
func footer(_ s:String,_ y:CGFloat) { label(s,56,y,1088,30,muted) }
func render(_ name:String,_ height:Int,_ draw:()->Void) {
    H=height
    guard let bmp=NSBitmapImageRep(bitmapDataPlanes:nil,pixelsWide:W,pixelsHigh:H,bitsPerSample:8,samplesPerPixel:4,hasAlpha:true,isPlanar:false,colorSpaceName:.deviceRGB,bytesPerRow:W*4,bitsPerPixel:32) else {fatalError("bitmap")}
    guard let ctx=NSGraphicsContext(bitmapImageRep:bmp) else{fatalError("context")}
    NSGraphicsContext.saveGraphicsState();NSGraphicsContext.current=ctx
    ctx.imageInterpolation = .high
    fill(0,0,CGFloat(W),CGFloat(H),paper)
    draw()
    ctx.flushGraphics();NSGraphicsContext.restoreGraphicsState()
    try! bmp.representation(using:.png,properties:[:])!.write(to:output.appendingPathComponent(name+".png"))
}
func leafWire(_ x:CGFloat,_ y:CGFloat,_ scale:CGFloat,_ c:NSColor,_ skew:CGFloat) {
    let pts:[CGPoint]=[CGPoint(x:x,y:y),CGPoint(x:x-42*scale+skew,y:y+41*scale),CGPoint(x:x,y:y+65*scale),CGPoint(x:x+42*scale+skew,y:y+41*scale),CGPoint(x:x,y:y+118*scale)]
    for edge in [(0,1),(1,4),(4,3),(3,0),(1,2),(2,3),(0,2),(2,4)] { line(pts[edge.0],pts[edge.1],c,width:3) }
    for q in pts { dot(q.x,q.y,4.5,c) }
}
let rootImg="tsg-root-foundation/results-v2/render-shared/full-front.png"
let groveBaseline="tsg-nes/results/grove-baseline/grove-front.png"
let groveResponse="tsg-nes/results/grove-responsive/grove-front.png"
let growthBase="tsg-growth-history/results/growth-"
let pruneBase="tsg-final-candidate/prune/"
let lodImage="tsg-vcts-leaf/results-v2/lod-comparison.png"

for ja in [true,false] {
 let lang=ja ? "ja":"en"
 func t(_ j:String,_ e:String)->String { ja ? j:e }
 render("01-structure-\(lang)",1490) {
    head(t("樹形を分けて、個体を残す","Share structure, retain individuals"),t("幹・枝・葉・地下根を接続契約で組み立てる","Compose trunk, branches, leaves and roots with attachment contracts"),t("構造","STRUCTURE"))
    box(56,246,590,650,card)
    image(rootImg,65,254,572,581,rad:10)
    label(t("実描画：Canopy地下根試作","Actual render: Canopy root study"),72,847,548,29,muted,.medium,.center)
    let items = [(t("幹","Trunk"),t("中心線・断面","Centerline · cross-section"),ochre),
                 (t("枝","Branches"),t("親器官・ソケット","Parent organ · socket"),forest),
                 (t("葉","Leaves"),t("付着・形・色","Attachment · shape · color"),color("577D3A")),
                 (t("根","Roots"),t("地下形状・接続境界","Belowground shape · boundary"),blue)]
    for (i,item) in items.enumerated() {
       let y=CGFloat(246+i*163)
       box(670,y,474,142,card)
       fill(670,y,8,142,item.2,rad:4)
       label(["T","B","L","R"][i],696,y+16,57,42,item.2,.bold)
       label(item.0,754,y+16,365,43,ink,.semibold)
       label(item.1,696,y+82,423,33,muted)
    }
    label(t("OCTS：接続型共有 ／ FOCS：構成契約","OCTS: shared connectivity / FOCS: organ contracts"),56,927,1088,43,forest,.bold)
    box(56,991,1088,287,card)
    label(t("概念図","Diagram"),78,1007,224,30,muted,.medium)
    leafWire(210,1063,0.95,forest,0)
    label(t("局所接続型","Local template"),100,1195,223,31,forest,.semibold,.center)
    arrow(329,1123,426,1123)
    leafWire(520,1067,0.93,ochre,10)
    leafWire(700,1052,1.07,blue,-12)
    label(t("個体の位置と色は保持","Individual position & color remain"),440,1195,660,34,ink,.semibold,.center)
    fill(56,1300,1088,67,graybg,rad:12)
    label(t("2個体22,245器官：型28 → 14 ／ 6メッシュ復元一致","2 trees · 22,245 organs · 28 → 14 templates · 6 mesh hashes match"),74,1311,1052,33,forest,.semibold,.center)
    lines([t("接続型が同じでも、ソケットが合わなければ組み替え不可。","Equal connectivity does not permit substitution unless attachments match."),
           t("負例：別個体の枝をそのまま交換すると最大1.712mのずれ。","Counterexample: swapping branches between specimens gave up to 1.712 m mismatch.")],56,1381,1088,31,muted,43)
 }
 render("02-environment-growth-\(lang)",1910) {
    head(t("環境に応じた成長と編集","Environment, growth and editing"),t("有限の資源配分・段階成長・剪定再成長の各試作","Separate trials of finite allocation, guided growth and regrowth"),t("環境・更新","ENVIRONMENT / UPDATE"))
    label(t("NES：個体差を残した環境応答","NES: environmental response with distinct individuals"),56,239,1088,44,forest,.bold)
    label(t("基準配置","Baseline"),56,304,530,36,ink,.semibold,.center)
    label(t("近隣応答","Neighborhood response"),614,304,530,36,ink,.semibold,.center)
    image(groveBaseline,56,352,530,331)
    image(groveResponse,614,352,530,331)
    arrow(590,517,610,517,forest,width:3)
    fill(56,704,1088,62,graybg,rad:12)
    label(t("混在葉セル 87 → 23（1m格子・衝突測定ではない）","Mixed leaf cells: 87 → 23 (1 m grid, not collision counts)"),70,713,1060,34,forest,.semibold,.center)
    label(t("実描画：3個体・1時刻の応答／実植物の成長ではない","Actual renders: three trees, one-snapshot response; not biological growth"),56,781,1088,30,muted)
    label(t("共通更新の流れ（概念図）","Shared update flow (diagram)"),56,846,1088,40,ink,.bold)
    let steps=[t("時刻の状態","Snapshot"),t("局所提案","Proposal"),t("資源配分","Allocation"),t("次の状態","Commit")]
    for(i,s) in steps.enumerated(){
      let x=56+CGFloat(i)*282
      box(x,913,242,87,i==2 ? soilbg:card)
      label(s,x+7,934,228,38,i==2 ? ochre:forest,.semibold,.center)
      if i<3 { arrow(x+250,955,x+274,955,muted,width:3) }
    }
    label(t("光列・土壌セル：共有提案と個別配分を分離。","Light columns and soil cells: share proposals, not individual allocations."),56,1015,1088,33,muted)
    label(t("POGS：段階器官成長共有","POGS: progressive organ growth"),56,1076,1088,40,forest,.bold)
    for (i,n) in [36,72,200].enumerated(){
      let x=56+CGFloat(i)*370
      image(growthBase+"\(n).png",x,1138,348,217)
      label(t("ステップ \(n)","Tick \(n)"),x,1364,348,32,ink,.medium,.center)
    }
    label(t("実描画：固定ガイドの段階成長。成熟時は9メッシュ一致。","Actual renders: guided stages; nine mesh payloads match at maturity."),56,1410,1088,31,muted)
    label(t("U05：剪定・再成長","U05: pruning and regrowth"),56,1468,1088,40,forest,.bold)
    let prune=[("before",t("剪定前","Before")),("pruned",t("剪定","Pruned")),("regrown",t("再成長","Regrown"))]
    for(i,stage) in prune.enumerated(){
      let x=56+CGFloat(i)*370
      image(pruneBase+stage.0+".png",x,1530,348,244)
      label(stage.1,x,1781,348,32,ink,.medium,.center)
    }
    footer(t("実描画：残存器官の状態を保持し、新しい器官に別IDを付与。","Actual renders: retain unchanged organs; assign fresh IDs to regenerated organs."),1831)
 }
 render("03-observation-\(lang)",1680) {
    head(t("視点で表現を変える","Change representation by view"),t("生育状態を保持し、観測条件に応じて描画を選ぶ","Keep growth state; select a rendering for each observation"),t("観測","OBSERVATION"))
    label(t("VCTS：画面上の葉の大きさで3段階","VCTS: three levels by projected leaf size"),56,239,1088,43,forest,.bold)
    label(t("元の葉","Original"),58,300,290,35,ink,.semibold,.center)
    label(t("選択表現","Selected"),350,300,290,35,ink,.semibold,.center)
    image(lodImage,56,350,584,664,rad:10)
    let tri=[("161,857",t("近景：精細","Near · detailed")),("85,689",t("中景：簡略","Mid · simplified")),("19,042",t("遠景：代理形状","Far · proxy mesh"))]
    for(i,item) in tri.enumerated(){
      let y=350+CGFloat(i)*221
      box(670,y,474,196,card)
      label(item.1,695,y+19,424,38,forest,.semibold)
      label(item.0,695,y+69,424,59,ink,.bold)
      label(t("葉の三角形数","Leaf triangles"),695,y+142,424,31,muted)
    }
    label(t("実描画の左右比較・段ごとの拡大率は異なる","Actual renders, left/right pairs; rows use different magnification."),56,1031,1088,31,muted)
    fill(56,1073,1088,58,graybg,rad:10)
    label(t("350m先でも、画角45° → 5°の望遠で精細表示へ復帰。","At 350 m, narrowing the field of view from 45° to 5° restores detail."),70,1080,1060,32,forest,.semibold,.center)
    label(t("DLFS：奥行き層で代理描画","DLFS: depth-layer proxy rendering"),56,1152,1088,42,forest,.bold)
    box(56,1217,1088,233,card)
    label(t("概念図：固定カメラでの前面実形状＋奥面代理","Diagram: fixed-view front geometry and rear proxy"),74,1235,1045,32,muted)
    // Optical axis / cross section, not a render.
    box(92,1310,166,105,bluebg,stroke:blue,rad:10)
    label(t("カメラ","Camera"),99,1342,152,37,blue,.semibold,.center)
    arrow(267,1362,359,1362,blue,width:3)
    for y in [1314.0,1352.0,1390.0] {
       let a=CGFloat(y), x=435+CGFloat((Int(y)%3)*14)
       let path=NSBezierPath();path.move(to:p(x-24,a));path.line(to:p(x+27,a-14));path.line(to:p(x+15,a+19));path.close();forest.setFill();path.fill()
       line(CGPoint(x:x-24,y:a),CGPoint(x:x+15,y:a+19),ink,width:1.6)
    }
    line(CGPoint(x:552,y:1299),CGPoint(x:552,y:1422),muted,width:3,dashed:true)
    box(662,1305,92,111,graybg,stroke:forest,rad:5)
    for j in 0..<4 { for i in 0..<3 { if (i+j)%3 != 0 { fill(672+CGFloat(i)*25,1314+CGFloat(j)*23,22,20,color((i+j)%2==0 ? "557D46":"93A66E"),rad:3) } } }
    label(t("手前の実葉","Front mesh"),352,1413,194,30,forest,.medium,.center)
    label(t("奥面の色・深度","Rear color/depth"),592,1413,223,30,forest,.medium,.center)
    arrow(767,1362,819,1362,muted,width:3)
    box(832,1306,281,112,soilbg,stroke:ochre,rad:10)
    label(t("条件外 → 直接","Outside → direct"),841,1339,263,33,ochre,.semibold,.center)
    lines([t("遮蔽や視点が変われば、代理を無条件に再利用しない。","Do not reuse a proxy unconditionally after occlusion or view changes."),
           t("画像・時間誤差と計算費を比較。自由視点の保証は未達。","Check image/temporal error and cost. Arbitrary viewpoints are not certified.")],56,1482,1088,34,muted,49)
    footer(t("v1.0実証：固定視点・事前校正された有限動線のみ限定。","v1.0 evidence: fixed views and a finite calibrated camera trajectory."),1602)
 }
 // Map: released IDs only. A separate pending extension strip below is explicit.
 for showCandidates in [false,true] {
 render(showCandidates ? "05-definition-map-candidates-\(lang)" : "04-definition-map-\(lang)",showCandidates ? 2260:1850) {
    head(t("TSGの定義系統","TSG definition map"),t("公開済みv1.0：4系統の契約と演算","Released v1.0: four families of contracts and methods"),t("全体構成","ARCHITECTURE"))
    box(56,242,1088,126,card,stroke:forest)
    label(t("個体状態：幹・枝・葉・根・環境・配置","Individual state: trunk, branch, leaf, root, environment, placement"),80,264,1040,36,ink,.semibold,.center)
    label("Sᵢ = (Tᵢ, Bᵢ, Lᵢ, Rᵢ, Eᵢ, Xᵢ)",80,312,1040,34,forest,.medium,.center)
    arrow(600,372,600,407)
    box(56,416,1088,300,graybg,stroke:forest)
    label(t("C  構造・構成契約","C  Structure / composition"),80,433,1040,46,forest,.bold)
    let cc=[("C01 STS",t("部分樹形共有","Subtree sharing")),("C02 OCTS",t("器官接続型共有","Connectivity templates")),("C03 FOCS",t("森林器官契約共有","Organ contracts"))]
    for(i,row) in cc.enumerated(){
       let x=80+CGFloat(i)*350
       box(x,501,330,166,card)
       label(row.0,x+14,517,302,37,forest,.semibold)
       label(row.1,x+14,572,302,35,ink,.medium)
    }
    line(CGPoint(x:600,y:716),CGPoint(x:600,y:746),forest,width:4)
    line(CGPoint(x:312,y:746),CGPoint(x:887,y:746),forest,width:4)
    arrow(312,746,312,781);arrow(887,746,887,781)
    box(56,792,530,574,card,stroke:ochre)
    box(614,792,530,574,card,stroke:blue)
    label(t("U  更新","U  Updates"),78,810,486,45,ochre,.bold)
    label(t("E  環境","E  Environment"),636,810,486,45,blue,.bold)
    let us=[("U01 PCS",t("局所経路分離・再結合","Path-copy sharing")),("U02 CGS",t("条件付き成長共有","Conditional growth")),("U03 POGS",t("段階器官成長共有","Progressive organ growth")),("U04 RGS",t("断面肥大共有","Radial growth")),("U05",t("剪定・再成長","Pruning and regrowth"))]
    let es=[("E01 NES",t("近隣環境契約","Neighborhood environment")),("E02",t("器官間資源輸送契約","Organ resource transport")),("E03",t("森林経時応答共有","Forest temporal response"))]
    for(i,row) in us.enumerated(){ let y=875+CGFloat(i)*91
      label(row.0,80,y,480,32,ochre,.semibold);label(row.1,80,y+36,480,36,ink,.medium)
      if i<4 {line(CGPoint(x:80,y:y+84),CGPoint(x:562,y:y+84),border,width:2)}
    }
    for(i,row) in es.enumerated(){let y=875+CGFloat(i)*91
      label(row.0,638,y,480,32,blue,.semibold);label(row.1,638,y+36,480,36,ink,.medium)
      if i<2 {line(CGPoint(x:638,y:y+84),CGPoint(x:1120,y:y+84),border,width:2)}
    }
    fill(638,1192,480,133,bluebg,rad:10)
    lines([t("提案と資源配分を分離","Separate proposals"),t("個体状態を個別に確定","from individual allocations")],653,1208,450,34,blue,47,.medium)
    arrow(594,1070,606,1070,muted,width:3) // Interaction link, not proof of composition.
    line(CGPoint(x:312,y:1366),CGPoint(x:312,y:1388),forest,width:4)
    line(CGPoint(x:887,y:1366),CGPoint(x:887,y:1388),forest,width:4)
    line(CGPoint(x:312,y:1388),CGPoint(x:887,y:1388),forest,width:4)
    arrow(600,1388,600,1421)
    box(56,1430,1088,351,card,stroke:forest)
    label(t("V  観測・描画（生育状態を変更しない）","V  Observation / rendering (growth state unchanged)"),80,1447,1040,42,forest,.bold)
    box(80,1515,480,114,graybg)
    box(640,1515,480,114,graybg)
    label("V01 VCTS",98,1527,444,33,forest,.semibold)
    label(t("視点条件付き樹形共有","View-conditioned sharing"),98,1568,444,36,ink,.medium)
    label("V02 DLFS",658,1527,444,33,forest,.semibold)
    label(t("深度層葉群共有","Depth-layer foliage sharing"),658,1568,444,36,ink,.medium)
    arrow(880,1632,880,1651,forest,width:3)
    box(640,1654,480,101,card)
    label("V02-A",658,1661,444,31,forest,.semibold)
    label(t("許容誤差付きDLFS","Calibrated finite-view contract"),658,1702,444,34,ink,.medium)
    label(t("観測条件で精細表示へ復帰","Fallback to direct when out of contract"),80,1681,480,33,muted,.medium,.center)
    // Candidate band: visually distinct from released scope.
    if showCandidates {
    box(56,1830,1088,301,soilbg,stroke:ochre,rad:17,dashed:true)
    label(t("追加研究候補（v1.0外）","Additional research candidates — outside v1.0"),80,1848,1040,43,ochre,.bold)
    let cand=[(t("U06  /  造形","U06  /  Layout"),t("葉群粗密配置","Foliage density layout")),(t("V01-B  ←  V01の選択方針","V01-B  ←  V01 selection policy"),t("四段階観測契約","Four-level observation")),(t("V03 PCGS  /  観測","V03 PCGS  /  Observation"),t("透過樹冠群共有","Porous crown groups")),(t("V03-A  ←  V03の下位方式","V03-A  ←  V03 submethod"),t("不透明・透過パッチ分割","Opaque/transparent patches"))]
    for(i,a) in cand.enumerated(){
      let col=i%2,row=i/2,x=80+CGFloat(col)*533,y=1913+CGFloat(row)*100
      label(a.0,x,y,505,30,ochre,.semibold)
      label(a.1,x,y+38,505,34,ink,.medium)
    }
    footer(t("矢印は責務の関係。全組合せの正しさを保証するものではない。","Arrows show responsibility, not a proof that every combination is valid."),2162)
    } else { footer(t("矢印は責務の関係。全組合せの正しさを保証するものではない。","Arrows show responsibility, not a proof that every combination is valid."),1800) }
 }
 }
}
