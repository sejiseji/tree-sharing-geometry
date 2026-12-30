import Foundation
import AVFoundation
import CoreGraphics
import CoreVideo
import ImageIO
import CoreMedia
let root=URL(fileURLWithPath:CommandLine.arguments[1])
let audit=URL(fileURLWithPath:CommandLine.arguments[2])
let dst=root.appendingPathComponent("docs/media/watch")
try FileManager.default.createDirectory(at:audit,withIntermediateDirectories:true)
func save(_ im:CGImage,_ path:URL,_ type:String="public.png") {
 let e=CGImageDestinationCreateWithURL(path as CFURL,type as CFString,1,nil)!
 CGImageDestinationAddImage(e,im,[kCGImageDestinationLossyCompressionQuality:0.88] as CFDictionary);precondition(CGImageDestinationFinalize(e))
}
func inspect(_ u:URL,_ lang:String,_ role:String)->[String:Any] {
 let a=AVURLAsset(url:u),t=a.tracks(withMediaType:.video).first!
 let d=t.formatDescriptions.first as! CMFormatDescription;let c=CMFormatDescriptionGetMediaSubType(d)
 let codec=String(bytes:[UInt8((c>>24)&255),UInt8((c>>16)&255),UInt8((c>>8)&255),UInt8(c&255)],encoding:.ascii)!
 precondition(t.naturalSize.width==1080 && t.naturalSize.height==1440 && t.nominalFrameRate==20 && abs(a.duration.seconds-13.5)<0.001 && codec=="avc1" && a.tracks(withMediaType:.audio).isEmpty)
 let reader=try! AVAssetReader(asset:a);let o=AVAssetReaderTrackOutput(track:t,outputSettings:[kCVPixelBufferPixelFormatTypeKey as String:kCVPixelFormatType_420YpCbCr8BiPlanarVideoRange])
 reader.add(o);precondition(reader.startReading());var n=0
 while let s=o.copyNextSampleBuffer(){precondition(abs(CMSampleBufferGetPresentationTimeStamp(s).seconds-Double(n)/20)<0.001);n+=1}
 precondition(reader.status == .completed && n==270)
 let generator=AVAssetImageGenerator(asset:a);generator.appliesPreferredTrackTransform=true
 generator.requestedTimeToleranceBefore = .zero;generator.requestedTimeToleranceAfter = .zero
 for frame in [10,70,130,190,260] {
  let im=try! generator.copyCGImage(at:CMTime(value:Int64(frame),timescale:20),actualTime:nil)
  save(im,audit.appendingPathComponent("\(lang)-\(role)-\(frame).png"))
  if role=="preview" && frame==10 {save(im,dst.appendingPathComponent("poster-"+lang+".jpg"),"public.jpeg")}
 }
 return ["language":lang,"role":role,"codec":codec,"width":t.naturalSize.width,"height":t.naturalSize.height,"fps":t.nominalFrameRate,"duration":a.duration.seconds,"audio_tracks":0,"frames":n,"pts_exact":true]
}
var rows:[[String:Any]]=[]
for l in ["ja","en","clean"] {
 rows.append(inspect(root.appendingPathComponent("research-v1.1-canopy/media/video/TSG-canopy-comparison-"+l+".mp4"),l,"original"))
 rows.append(inspect(dst.appendingPathComponent("comparison-"+l+".mp4"),l,"preview"))
}
let data=try JSONSerialization.data(withJSONObject:rows,options:[.prettyPrinted,.sortedKeys])
try data.write(to:audit.appendingPathComponent("metadata.json"))
print("PASS 6 videos x 270 decoded frames, PTS, codec and 30 decoded PNG samples")
