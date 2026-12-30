import Foundation
import AVFoundation
import CoreGraphics
import CoreVideo
import ImageIO
let folder=URL(fileURLWithPath:CommandLine.arguments[1]);let out=folder.appendingPathComponent("TSG-growth-prune-regrowth.mp4")
let manifest=try JSONSerialization.jsonObject(with:Data(contentsOf:folder.appendingPathComponent("frame-manifest.json"))) as! [[String:Any]]
func load(_ r:[String:Any])->CGImage{
 let p=folder.appendingPathComponent("frames").appendingPathComponent(r["file"] as! String)
 return CGImageSourceCreateImageAtIndex(CGImageSourceCreateWithURL(p as CFURL,nil)!,0,nil)!
}
let first=load(manifest[0]);let w=first.width,h=first.height;let fps:Int32=30
let writer=try AVAssetWriter(outputURL:out,fileType:.mp4);writer.shouldOptimizeForNetworkUse=true
let input=AVAssetWriterInput(mediaType:.video,outputSettings:[AVVideoCodecKey:AVVideoCodecType.h264,AVVideoWidthKey:w,AVVideoHeightKey:h,AVVideoCompressionPropertiesKey:[AVVideoAverageBitRateKey:3_000_000,AVVideoExpectedSourceFrameRateKey:fps,AVVideoMaxKeyFrameIntervalKey:30,AVVideoProfileLevelKey:AVVideoProfileLevelH264HighAutoLevel]])
input.expectsMediaDataInRealTime=false
let adaptor=AVAssetWriterInputPixelBufferAdaptor(assetWriterInput:input,sourcePixelBufferAttributes:[kCVPixelBufferPixelFormatTypeKey as String:kCVPixelFormatType_32BGRA,kCVPixelBufferWidthKey as String:w,kCVPixelBufferHeightKey as String:h,kCVPixelBufferCGImageCompatibilityKey as String:true,kCVPixelBufferCGBitmapContextCompatibilityKey as String:true])
guard writer.canAdd(input)else{fatalError("writer input")}
writer.add(input);guard writer.startWriting()else{fatalError(String(describing:writer.error))};writer.startSession(atSourceTime:.zero)
let space=CGColorSpace(name:CGColorSpace.sRGB)!;let pool=adaptor.pixelBufferPool!
var index=0;var checks:[(Int,Int,Int)]=[]
for (j,r) in manifest.enumerated(){
 let n=r["repeat"] as! Int,t=r["tick"] as! Int
 if [0,52,96,204,205,236,272].contains(t){checks.append((j,index+n/2,t))}
 try autoreleasepool{
  let im=load(r);assert(im.width==w && im.height==h)
  for _ in 0..<n{
   while !input.isReadyForMoreMediaData{if writer.status == .failed{fatalError("encode failed")};Thread.sleep(forTimeInterval:0.002)}
   var buf:CVPixelBuffer?;assert(CVPixelBufferPoolCreatePixelBuffer(nil,pool,&buf)==kCVReturnSuccess);let b=buf!
   CVPixelBufferLockBaseAddress(b,[]);let ctx=CGContext(data:CVPixelBufferGetBaseAddress(b),width:w,height:h,bitsPerComponent:8,bytesPerRow:CVPixelBufferGetBytesPerRow(b),space:space,bitmapInfo:CGImageAlphaInfo.premultipliedFirst.rawValue|CGBitmapInfo.byteOrder32Little.rawValue)!
   ctx.draw(im,in:CGRect(x:0,y:0,width:w,height:h));CVPixelBufferUnlockBaseAddress(b,[])
   assert(adaptor.append(b,withPresentationTime:CMTime(value:Int64(index),timescale:fps)));index+=1
  }
 }
}
input.markAsFinished();let sem=DispatchSemaphore(value:0);writer.finishWriting{sem.signal()};sem.wait();assert(writer.status == .completed)
let asset=AVURLAsset(url:out);let v=asset.tracks(withMediaType:.video);let a=asset.tracks(withMediaType:.audio)
assert(v.count==1 && a.isEmpty)
let duration=asset.duration.seconds
assert(abs(duration-Double(index)/30.0)<0.1)
print("VERIFY",w,h,"fps",v[0].nominalFrameRate,"duration",duration,"frames",index,"silent",a.isEmpty)
let generator=AVAssetImageGenerator(asset:asset);generator.appliesPreferredTrackTransform=true;generator.requestedTimeToleranceBefore = .zero;generator.requestedTimeToleranceAfter = .zero
for (_,i,t) in checks{
 let im=try generator.copyCGImage(at:CMTime(value:Int64(i),timescale:fps),actualTime:nil)
 let dest=CGImageDestinationCreateWithURL(folder.appendingPathComponent("decoded-t"+String(t)+".jpg") as CFURL,"public.jpeg" as CFString,1,nil)!
 CGImageDestinationAddImage(dest,im,[kCGImageDestinationLossyCompressionQuality:0.95] as CFDictionary);assert(CGImageDestinationFinalize(dest))
}
print("Decoded",checks.count,"key-frame positions")
