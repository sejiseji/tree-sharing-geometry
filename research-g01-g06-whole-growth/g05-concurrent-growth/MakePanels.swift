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
panel(["close-00","close-32"],["00 / pruning complete","32 / concurrent crown and regrowth"],"whole-tree-before-after",2)
panel(["close-00","close-08","close-16","close-24","close-32"],["00 / start","08 / generation 1","16 / generation 2","24 / generation 3","32 / generation 4"],"whole-tree-growth-stages",3)
