import Foundation
import AVFoundation
import CoreGraphics
import CoreVideo
import ImageIO
let W=1152,H=1000
let name=CommandLine.arguments[1];let out=URL(fileURLWithPath:"results-refined/\(name)-30-generations.mp4")
try? FileManager.default.removeItem(at:out)
let writer=try AVAssetWriter(outputURL:out,fileType:.mp4)
let input=AVAssetWriterInput(mediaType:.video,outputSettings:[AVVideoCodecKey:AVVideoCodecType.h264,AVVideoWidthKey:W,AVVideoHeightKey:H,AVVideoCompressionPropertiesKey:[AVVideoAverageBitRateKey:2_500_000]])
let adaptor=AVAssetWriterInputPixelBufferAdaptor(assetWriterInput:input,sourcePixelBufferAttributes:[kCVPixelBufferPixelFormatTypeKey as String:kCVPixelFormatType_32BGRA,kCVPixelBufferWidthKey as String:W,kCVPixelBufferHeightKey as String:H])
writer.add(input);precondition(writer.startWriting());writer.startSession(atSourceTime:.zero)
var frame=0
for tick in 0...30 {
 let path=String(format:"results-refined/\(name)-%02d.png",tick)
 let im=CGImageSourceCreateImageAtIndex(CGImageSourceCreateWithURL(URL(fileURLWithPath:path)as CFURL,nil)!,0,nil)!
 var buf:CVPixelBuffer?
 precondition(CVPixelBufferPoolCreatePixelBuffer(nil,adaptor.pixelBufferPool!,&buf)==kCVReturnSuccess)
 let b=buf!;CVPixelBufferLockBaseAddress(b,[]);let c=CGContext(data:CVPixelBufferGetBaseAddress(b),width:W,height:H,bitsPerComponent:8,bytesPerRow:CVPixelBufferGetBytesPerRow(b),space:CGColorSpace(name:CGColorSpace.sRGB)!,bitmapInfo:CGBitmapInfo.byteOrder32Little.rawValue|CGImageAlphaInfo.premultipliedFirst.rawValue)!
 c.draw(im,in:CGRect(x:0,y:0,width:W,height:H));CVPixelBufferUnlockBaseAddress(b,[])
 let hold=tick==0 ? 20 : tick==30 ? 25 : 11
 for _ in 0..<hold {
  while !input.isReadyForMoreMediaData {Thread.sleep(forTimeInterval:0.005)}
  precondition(adaptor.append(b,withPresentationTime:CMTime(value:Int64(frame),timescale:30)));frame+=1
 }
}
input.markAsFinished();let semaphore=DispatchSemaphore(value:0);writer.finishWriting{semaphore.signal()};semaphore.wait();precondition(writer.status == .completed)
print("PASS 31 actual render frames, \(frame) display frames, \(Double(frame)/30) seconds, silent H.264")
