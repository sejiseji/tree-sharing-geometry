import AppKit
import Foundation
let args = CommandLine.arguments
let p = URL(fileURLWithPath:args[1])
let o = URL(fileURLWithPath:args[2])
let metadata = try JSONSerialization.jsonObject(with:Data(contentsOf:URL(fileURLWithPath:args[3]))) as! [String:Any]
let base = NSImage(contentsOf:p)!
let w = 1480, h = 640
let dst = NSBitmapImageRep(bitmapDataPlanes:nil,pixelsWide:w,pixelsHigh:h,bitsPerSample:8,samplesPerPixel:4,hasAlpha:true,isPlanar:false,colorSpaceName:.deviceRGB,bytesPerRow:0,bitsPerPixel:0)!
NSGraphicsContext.saveGraphicsState()
NSGraphicsContext.current = NSGraphicsContext(bitmapImageRep:dst)
base.draw(in:NSRect(x:0,y:0,width:w,height:h))
func title(_ txt:String, _ x:Double,_ y:Double,_ size:Double,_ color:NSColor,_ weight:NSFont.Weight = .medium) {
 let a:[NSAttributedString.Key:Any] = [.font:NSFont.systemFont(ofSize:size,weight:weight),.foregroundColor:color]
 (txt as NSString).draw(at:NSPoint(x:x,y:Double(h)-y-size-6),withAttributes:a)
}
let ink=NSColor(calibratedRed:0.08,green:0.16,blue:0.22,alpha:1)
let mid=NSColor(calibratedRed:0.25,green:0.34,blue:0.39,alpha:1)
title(metadata["title"] as! String,26,18,29,ink,.bold)
title(metadata["subtitle"] as! String,27,58,17,mid,.regular)
for (i,label) in ["DIRECT · L0","SELECTED PROXY","PREDICTED SUPPORT","ACTUAL RGB DIFFERENCE"].enumerated() {
 title(label,Double(26+i*365),128,18,ink,.semibold)
}
title(metadata["footer"] as! String,26,533,22,ink,.bold)
title(metadata["legend"] as! String,26,573,16,mid,.regular)
NSGraphicsContext.restoreGraphicsState()
try dst.representation(using:.png,properties:[:])!.write(to:o)
