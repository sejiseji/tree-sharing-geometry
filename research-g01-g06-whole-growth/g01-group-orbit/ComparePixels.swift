import Foundation
import CoreGraphics
import ImageIO
func image(_ path:String)->CGImage {
  CGImageSourceCreateImageAtIndex(CGImageSourceCreateWithURL(URL(fileURLWithPath:path) as CFURL,nil)!,0,nil)!
}
func rgb(_ img:CGImage)->[UInt8]{
  var buf=[UInt8](repeating:0,count:img.width*img.height*4)
  buf.withUnsafeMutableBytes { ptr in
    let c=CGContext(data:ptr.baseAddress,width:img.width,height:img.height,bitsPerComponent:8,bytesPerRow:img.width*4,space:CGColorSpace(name:CGColorSpace.sRGB)!,bitmapInfo:CGImageAlphaInfo.noneSkipLast.rawValue)!
    c.draw(img,in:CGRect(x:0,y:0,width:img.width,height:img.height))
  }
  return buf
}
let a=image("results/direct-forest.png")
let baseline=rgb(a)
for name in ["direct-repeat","shared-forest","shared-forest-2mm","shared-forest-4mm"] {
  let other=image("results/"+name+".png")
  precondition(a.width==other.width && a.height==other.height)
  let b=rgb(other)
  var changed=0, big=0, sum=0, maxDelta=0
  for i in stride(from:0,to:b.count,by:4) {
    var d=0
    for j in 0..<3 {
      let delta=abs(Int(baseline[i+j])-Int(b[i+j]))
      sum+=delta;d=max(d,delta)
    }
    if d>0 { changed+=1 }
    if d>20 { big+=1 }
    maxDelta=max(maxDelta,d)
  }
  let n=a.width*a.height
  print("\(name): \(n) pixels, changed \(changed), >20 component \(big), max \(maxDelta), MAE component \(Double(sum)/Double(n*3))")
}
