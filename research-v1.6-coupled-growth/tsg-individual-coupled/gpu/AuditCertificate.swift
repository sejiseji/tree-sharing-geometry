import Foundation
import CoreGraphics
import ImageIO
let dir=URL(fileURLWithPath:CommandLine.arguments[1])
func bytes(_ label:String)->(Int,Int,[UInt8]){
 let im=CGImageSourceCreateImageAtIndex(CGImageSourceCreateWithURL(dir.appendingPathComponent(label+".png") as CFURL,nil)!,0,nil)!
 let w=im.width,h=im.height;var a=[UInt8](repeating:0,count:w*h*4)
 a.withUnsafeMutableBytes{p in
  let ctx=CGContext(data:p.baseAddress,width:w,height:h,bitsPerComponent:8,bytesPerRow:w*4,space:CGColorSpace(name:CGColorSpace.sRGB)!,bitmapInfo:CGImageAlphaInfo.premultipliedLast.rawValue|CGBitmapInfo.byteOrder32Big.rawValue)!
  ctx.draw(im,in:CGRect(x:0,y:0,width:w,height:h))
 }
 return(w,h,a)
}

var out:[[String:Any]]=[]
for reference in ["forest-m0","forest-m1"]{
 let(w,h,a)=bytes(reference);let(bw,bh,b)=bytes("certificate-forest");assert(w==bw && h==bh);let p=w*h
 var sum=0,any=0,over=0
 for i in stride(from:0,to:p*4,by:4){let r=abs(Int(a[i])-Int(b[i])),g=abs(Int(a[i+1])-Int(b[i+1])),bl=abs(Int(a[i+2])-Int(b[i+2]));sum+=r+g+bl;any+=max(r,g,bl)>0 ? 1:0;over+=max(r,g,bl)>16 ? 1:0}
 let mae=Double(sum)/Double(p*3),frac=Double(over)/Double(p),support=Double(any)/Double(p)
 let accepted=mae<=1 && frac<=0.005 && support<=0.05
 out.append(["reference":reference,"mae":mae,"over16":frac,"any_diff":support,"pass":accepted]);assert(accepted)
}
try JSONSerialization.data(withJSONObject:out,options:[.prettyPrinted,.sortedKeys]).write(to:dir.appendingPathComponent("certificate-image-audit.json"));print(out)
