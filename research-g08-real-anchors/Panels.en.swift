import Foundation
import CoreGraphics
import CoreText
import ImageIO
let cs=CGColorSpace(name:CGColorSpace.sRGB)!
func ctx(_ w:Int,_ h:Int)->CGContext{CGContext(data:nil,width:w,height:h,bitsPerComponent:8,bytesPerRow:0,space:cs,bitmapInfo:CGImageAlphaInfo.noneSkipLast.rawValue)!}
func text(_ c:CGContext,_ s:String,_ x:CGFloat,_ y:CGFloat,_ size:CGFloat=28,_ col:CGColor=CGColor(red:0.92,green:0.95,blue:0.92,alpha:1)){
 let a=NSAttributedString(string:s,attributes:[NSAttributedString.Key(kCTFontAttributeName as String):CTFontCreateWithName("HiraginoSans-W5" as CFString,size,nil),NSAttributedString.Key(kCTForegroundColorAttributeName as String):col])
 c.textPosition=CGPoint(x:x,y:y);CTLineDraw(CTLineCreateWithAttributedString(a),c)
}
func save(_ c:CGContext,_ n:String){let d=CGImageDestinationCreateWithURL(URL(fileURLWithPath:n+".png")as CFURL,"public.png"as CFString,1,nil)!;CGImageDestinationAddImage(d,c.makeImage()!,nil);precondition(CGImageDestinationFinalize(d))}
func im(_ name:String)->CGImage{CGImageSourceCreateImageAtIndex(CGImageSourceCreateWithURL(URL(fileURLWithPath:"rendered/"+name+".png")as CFURL,nil)!,0,nil)!}
func panel(_ names:[String],_ labels:[String],_ output:String,_ cols:Int,_ subtitle:String){
 let w=520,h=491,head=51,gap=10,rows=(names.count+cols-1)/cols,W=cols*w+(cols+1)*gap,H=rows*(h+head)+(rows+1)*gap+80
 let c=ctx(W,H);c.setFillColor(red:0.07,green:0.13,blue:0.115,alpha:1);c.fill(CGRect(x:0,y:0,width:W,height:H))
 text(c,subtitle,18,CGFloat(H-51),34)
 for i in 0..<names.count{
  let x=gap+(i%cols)*(w+gap),y=H-80-gap-(i/cols+1)*(h+head)-(i/cols)*gap
  c.draw(im(names[i]),in:CGRect(x:x,y:y,width:w,height:h));text(c,labels[i],CGFloat(x+12),CGFloat(y+h+13),26)
 }
 save(c,output)
}
let treenames=["broad","open","lean"]
let jp=["Broad","Open","Lean"]
var names=[String](),labels=[String]()
for (i,n) in treenames.enumerated(){for (j,p) in ["initial","easy","limited"].enumerated(){names.append(n+"-"+p);labels.append(jp[i]+" / "+["Original","EASY tick 24","Limited tick 24"][j])}}
panel(names,labels,"G08-ThreeTrees-en",3,"G08 | Existing trees: radial growth and pruning")
names=[];labels=[]
for (i,n) in treenames.enumerated(){for (j,p) in ["easy","limited"].enumerated(){names.append(n+"-detail-"+p);labels.append(jp[i]+" / "+["EASY after recut","Limited supply"][j])}}
panel(names,labels,"G08-AnchorCloseup-en",2,"G08 | Attachment detail (surrounding foliage hidden)")
