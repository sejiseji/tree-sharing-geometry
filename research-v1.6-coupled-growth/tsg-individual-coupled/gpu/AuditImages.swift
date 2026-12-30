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
var report:[[String:Any]]=[]
for label in ["stress-96","stress-205","stress-235","stress-317","forest"]{
 for d in (label=="forest" ? [0]:[24,80,160]){
  let key=label=="forest" ? label:label+"-d"+String(d)
  let (w,h,a)=bytes(key+"-m0");let p=w*h
  for m in [1,2]{
   let (bw,bh,b)=bytes(key+"-m"+String(m));assert(w==bw && h==bh)
   var sum=0,any=0,over=0,maxdiff=0
   for i in stride(from:0,to:p*4,by:4){
    let r=abs(Int(a[i])-Int(b[i])),g=abs(Int(a[i+1])-Int(b[i+1])),bl=abs(Int(a[i+2])-Int(b[i+2]))
    let e=max(r,g,bl);sum+=r+g+bl;maxdiff=max(maxdiff,e);any+=e>0 ? 1:0;over+=e>16 ? 1:0
   }
   let mae=Double(sum)/Double(p*3),frac=Double(over)/Double(p),support=Double(any)/Double(p)
   let accepted=mae<=1 && frac<=0.005 && support<=0.05
   report.append(["case":key,"mode":m,"width":w,"height":h,"mean_rgb_error":mae,"over16_fraction":frac,"any_diff_fraction":support,"max_channel_error":maxdiff,"accepted":accepted])
  }
 }
}
try JSONSerialization.data(withJSONObject:report,options:[.prettyPrinted,.sortedKeys]).write(to:dir.appendingPathComponent("image-audit.json"))
for r in report {print(r["case"]!,r["mode"]!,r["accepted"]!,r["mean_rgb_error"]!,r["over16_fraction"]!,r["any_diff_fraction"]!)}
