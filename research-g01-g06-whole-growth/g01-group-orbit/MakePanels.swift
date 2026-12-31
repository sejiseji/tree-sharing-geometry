import Foundation
import CoreGraphics
import CoreText
import ImageIO
func image(_ name:String)->CGImage {
  CGImageSourceCreateImageAtIndex(CGImageSourceCreateWithURL(URL(fileURLWithPath:"results/"+name+".png") as CFURL,nil)!,0,nil)!
}
let names=["direct-forest","shared-forest","shared-forest-2mm","shared-forest-4mm"]
let labels=["DIRECT / original","1 mm / 5.6% less position data","2 mm / 31.1% less position data","4 mm / 51.6% less position data"]
let imgs=names.map{image($0)}
let w=imgs[0].width,h=imgs[0].height,margin=10,title=48,W=w*2+margin*3,H=(h+title)*2+margin*3
let c=CGContext(data:nil,width:W,height:H,bitsPerComponent:8,bytesPerRow:0,space:CGColorSpace(name:CGColorSpace.sRGB)!,bitmapInfo:CGImageAlphaInfo.noneSkipLast.rawValue)!
c.setFillColor(red:0.07,green:0.11,blue:0.10,alpha:1);c.fill(CGRect(x:0,y:0,width:W,height:H))
for i in 0..<4 {
 let x=margin+(i%2)*(w+margin), y=H-margin-(i/2+1)*(h+title)-i/2*margin
 c.draw(imgs[i],in:CGRect(x:x,y:y,width:w,height:h))
 let att=NSAttributedString(string:labels[i],attributes:[NSAttributedString.Key(kCTFontAttributeName as String):CTFontCreateWithName("HelveticaNeue-Medium" as CFString,30,nil),NSAttributedString.Key(kCTForegroundColorAttributeName as String):CGColor(red:0.91,green:0.94,blue:0.91,alpha:1)])
 c.textPosition=CGPoint(x:x+18,y:y+h+12);CTLineDraw(CTLineCreateWithAttributedString(att),c)
}
let dest=CGImageDestinationCreateWithURL(URL(fileURLWithPath:"results/orbit-comparison.png") as CFURL,"public.png" as CFString,1,nil)!
CGImageDestinationAddImage(dest,c.makeImage()!,nil);precondition(CGImageDestinationFinalize(dest))
