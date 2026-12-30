import Foundation
import CoreGraphics
import CoreText
import ImageIO
let root=URL(fileURLWithPath:CommandLine.arguments[1]),lang=CommandLine.arguments[2]
let info=try JSONSerialization.jsonObject(with:Data(contentsOf:root.appendingPathComponent("crop.json"))) as! [String:Any]
let W=1440,H=1050,space=CGColorSpace(name:CGColorSpace.sRGB)!
let ctx=CGContext(data:nil,width:W,height:H,bitsPerComponent:8,bytesPerRow:0,space:space,bitmapInfo:CGImageAlphaInfo.noneSkipLast.rawValue)!
let bg=CGColor(srgbRed:0.96,green:0.97,blue:0.95,alpha:1),ink=CGColor(srgbRed:0.12,green:0.23,blue:0.19,alpha:1),muted=CGColor(srgbRed:0.32,green:0.42,blue:0.38,alpha:1),accent=CGColor(srgbRed:0.16,green:0.44,blue:0.34,alpha:1)
ctx.setFillColor(bg);ctx.fill(CGRect(x:0,y:0,width:W,height:H))
func t(_ jp:String,_ en:String)->String{lang=="ja" ? jp:en}
func label(_ s:String,_ x:Int,_ y:Int,_ size:CGFloat,_ color:CGColor){
 let attrs=[kCTFontAttributeName:CTFontCreateWithName("HiraginoSans-W5" as CFString,size,nil),kCTForegroundColorAttributeName:color] as CFDictionary
 ctx.textPosition=CGPoint(x:x,y:y)
 CTLineDraw(CTLineCreateWithAttributedString(CFAttributedStringCreate(nil,s as CFString,attrs)!),ctx)
}
func img(_ n:String)->CGImage {CGImageSourceCreateImageAtIndex(CGImageSourceCreateWithURL(root.appendingPathComponent(n) as CFURL,nil)!,0,nil)!}
func fit(_ im:CGImage,_ x:Int,_ y:Int,_ ww:Int,_ hh:Int){
 let s=min(Double(ww)/Double(im.width),Double(hh)/Double(im.height))
 let w=Double(im.width)*s,h=Double(im.height)*s;ctx.interpolationQuality = .none
 ctx.draw(im,in:CGRect(x:Double(x)+(Double(ww)-w)/2,y:Double(y)+(Double(hh)-h)/2,width:w,height:h))
}
label(t("4本の杉が、画面の誤差予算を共有","Four cedars share one screen error budget"),42,985,42,ink)
label(t("Godot実描画・中心領域拡大・単一視点・同一風位相","Actual Godot frames · enlarged center crop · matched view and wind"),42,938,26,muted)
label(t("直接（L0×4）","Direct (L0 × 4)"),42,884,28,accent)
label(t("木ごとに自動選択（L0 / L2 / L2 / L2）","Per-tree selection (L0 / L2 / L2 / L2)"),718,884,28,accent)
fit(img("direct-crop.png"),42,630,650,235);fit(img("selected-crop.png"),718,630,650,235)
label(t("予測した変化の支持領域","Predicted change support"),42,575,28,accent)
fit(img("overlay-crop.png"),42,317,900,230)
fit(img("selected-full.png"),1030,300,320,320)
label(t("実画角（720×720）","Actual view (720 × 720)"),1030,270,19,muted)
label(t("黄：保守上界　桃：実差の画素（可視化色）","Yellow: conservative support   Magenta: actual changed pixels"),42,275,22,muted)
let bound=info["bound"] as! Int,sum=info["sum_bound"] as! Int,budget=info["budget"] as! Int,actual=info["actual_changed"] as! Int
label(t("単純加算 \(sum)画素 → 合併 \(bound)画素","Sum \(sum) pixels → union \(bound) pixels"),42,188,38,ink)
label(t("許容 \(budget)画素（画面1%） / 実差 \(actual)画素 / 範囲外 0画素","Budget \(budget) pixels (1%) / actual \(actual) / outside 0"),42,135,27,accent)
label(t("絶対差画素数の上界。葉の局所IoUや自由な照明・影の保証ではない。","Absolute changed-pixel bound; not local IoU, lighting or shadow certification."),42,69,24,muted)
let d=CGImageDestinationCreateWithURL(root.appendingPathComponent("forest-budget-"+lang+".png") as CFURL,"public.png" as CFString,1,nil)!
CGImageDestinationAddImage(d,ctx.makeImage()!,nil);assert(CGImageDestinationFinalize(d))
