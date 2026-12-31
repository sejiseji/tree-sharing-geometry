import Foundation
import CoreGraphics
import CoreText
import ImageIO
let cs=CGColorSpace(name:CGColorSpace.sRGB)!
func ctx(_ w:Int,_ h:Int)->CGContext{CGContext(data:nil,width:w,height:h,bitsPerComponent:8,bytesPerRow:0,space:cs,bitmapInfo:CGImageAlphaInfo.noneSkipLast.rawValue)!}
func text(_ c:CGContext,_ s:String,_ x:CGFloat,_ y:CGFloat,_ size:CGFloat=26,_ col:CGColor=CGColor(red:0.92,green:0.95,blue:0.92,alpha:1)){
 let a=NSAttributedString(string:s,attributes:[NSAttributedString.Key(kCTFontAttributeName as String):CTFontCreateWithName("HelveticaNeue-Medium" as CFString,size,nil),NSAttributedString.Key(kCTForegroundColorAttributeName as String):col])
 c.textPosition=CGPoint(x:x,y:y);CTLineDraw(CTLineCreateWithAttributedString(a),c)
}
func save(_ c:CGContext,_ name:String){let d=CGImageDestinationCreateWithURL(URL(fileURLWithPath:"results/"+name+".png")as CFURL,"public.png"as CFString,1,nil)!;CGImageDestinationAddImage(d,c.makeImage()!,nil);precondition(CGImageDestinationFinalize(d))}
func im(_ name:String)->CGImage{CGImageSourceCreateImageAtIndex(CGImageSourceCreateWithURL(URL(fileURLWithPath:"results/"+name+".png")as CFURL,nil)!,0,nil)!}
func panel(_ names:[String],_ labels:[String],_ name:String,_ columns:Int){
 let w=864,h=750,title=48,gap=8,rows=(names.count+columns-1)/columns,W=columns*w+(columns+1)*gap,H=rows*(h+title)+(rows+1)*gap
 let c=ctx(W,H);c.setFillColor(red:0.07,green:0.105,blue:0.095,alpha:1);c.fill(CGRect(x:0,y:0,width:W,height:H))
 for i in 0..<names.count {
 let x=gap+(i%columns)*(w+gap),y=H-gap-(i/columns+1)*(h+title)-(i/columns)*gap
 c.draw(im(names[i]),in:CGRect(x:x,y:y,width:w,height:h));text(c,labels[i],CGFloat(x+18),CGFloat(y+h+11),28)
 }
 save(c,name)
}
panel(["before","cut","easy-stage2","easy-stage4","wide-seed7","wide-seed42"],["Original","Pruned / EASY start","Stage 2 / 8","Stage 4 / 8","Stage 8 / seed 7","Stage 8 / seed 42"],"easy-growth-panel",3)
panel(["unguided","wide-seed7","upright-seed7","wide-seed42"],["Natural proposal / seed 7","Wide intent / seed 7","Upright intent / seed 7","Wide intent / seed 42"],"intent-panel",2)
panel(["wide-seed7","open-guided","lean-guided"],["Broad / seed 7","Open / seed 17","Lean / seed 42"],"individual-panel",3)
struct F:Decodable{let name:String;let state:String;let goal:String;let intent:Int;let prob_within_1m:Double?}
let f=try JSONDecoder().decode([F].self,from:Data(contentsOf:URL(fileURLWithPath:"results/probabilities.json")))
let W=1400,H=900,c=ctx(W,H)
c.setFillColor(red:0.07,green:0.105,blue:0.095,alpha:1);c.fill(CGRect(x:0,y:0,width:W,height:H))
text(c,"Pruning-conditioned growth probability",56,833,42)
text(c,"Probability that the selected shoot-guide endpoint falls within 1 m of the intent",56,785,26)
for (i,n) in ["broad","open","lean"].enumerated(){
 for (j,g) in ["wide","upright"].enumerated(){
  let row=i*2+j,y=690-row*96
  text(c,n.capitalized+" / "+g.capitalized,60,CGFloat(y+10),26)
  for k in 0..<2{
   let intent=k*2,p=f.first{$0.name==n&&$0.state=="cut"&&$0.goal==g&&$0.intent==intent}!.prob_within_1m!
   let yy=y-k*28;let x:CGFloat=385
   c.setFillColor(red:k==0 ? 0.48:0.35,green:k==0 ? 0.53:0.77,blue:k==0 ? 0.52:0.60,alpha:1)
   c.fill(CGRect(x:x,y:CGFloat(yy),width:CGFloat(p*790),height:20))
   text(c,String(format:"%.1f%%",p*100),x+CGFloat(p*790)+12,CGFloat(yy),20)
  }
 }
}
text(c,"Gray: no guide   Green: guide bias   ·   Exact categorical probabilities, not biology",60,40,24)
save(c,"probability-chart")
