import Foundation
import AVFoundation
import CoreGraphics
import CoreVideo
import ImageIO
import CoreText

let pm=FileManager.default
let args=CommandLine.arguments
let folder=URL(fileURLWithPath:args[1])
let lang=args[2]
let W=1080,H=1440;let fps:Int32=20
let space=CGColorSpace(name:CGColorSpace.sRGB)!
let species=["camphor","pine","ginkgo","cedar"]
let namesEN=["Camphor","Pine","Ginkgo","Japanese cedar"]
let namesJA=["楠","松","銀杏","杉"]
let modes=["FullAuth","FarAuth","MixedAuth","PatchAuth"]
let labelsEN=["Full geometry","Leaf LOD","Mixed · cutout","Patch · opaque + cutout"]
let labelsJA=["全形状","葉 LOD","混合・切り抜き","パッチ・不透明＋切り抜き"]
let notesEN=[
 ["Patch changes canopy mass and open gaps.","27 m mask IoU (prior test): LOD .927 | Patch .809"],
 ["Patch loses fine needle details.","27 m mask IoU (prior test): LOD .700 | Patch .536"],
 ["Patch changes fan leaves and open gaps.","27 m mask IoU (prior test): LOD .969 | Patch .741"],
 ["Prior test: 16 trees · 65 m · M4 Pro · shadows off","GPU median: LOD 2.22–2.36 ms | Patch 1.29 ms","65 m leaf-mask IoU: LOD .902 | Patch .885"]
]
let notesJA=[
 ["パッチは樹冠を塊状にし、空隙も変えてしまう。","27 mの葉マスクIoU（既往計測）：LOD .927｜パッチ .809"],
 ["パッチでは細い針葉の情報が失われる。","27 mの葉マスクIoU（既往計測）：LOD .700｜パッチ .536"],
 ["パッチでは扇形の葉や空隙が変わる。","27 mの葉マスクIoU（既往計測）：LOD .969｜パッチ .741"],
 ["既往計測：16本・65 m・M4 Pro・影なし","GPU時間中央値：LOD 2.22–2.36 ms｜パッチ 1.29 ms","65 m葉マスクIoU：LOD .902｜パッチ .885"]
]
func rgb(_ r:Double,_ g:Double,_ b:Double)->CGColor {
 CGColor(srgbRed:r,green:g,blue:b,alpha:1)
}
let ink=rgb(0.92,0.95,0.96), muted=rgb(0.66,0.74,0.80), dark=rgb(0.07,0.11,0.15), pale=rgb(0.72,0.88,0.76)
func rect(_ x:Int,_ y:Int,_ w:Int,_ h:Int)->CGRect {CGRect(x:x,y:H-y-h,width:w,height:h)}
func fill(_ ctx:CGContext,_ c:CGColor,_ r:CGRect) {ctx.setFillColor(c);ctx.fill(r)}
func label(_ ctx:CGContext,_ s:String,_ x:Int,_ fromTop:Int,_ size:Double,_ c:CGColor,_ bold:Bool=false) {
 let font=CTFontCreateWithName((lang=="ja" ? (bold ? "HiraginoSans-W6":"HiraginoSans-W3") : (bold ? "HelveticaNeue-Medium":"HelveticaNeue")) as CFString,size,nil)
 let attrs=[kCTFontAttributeName:font,kCTForegroundColorAttributeName:c] as CFDictionary
 let str=CFAttributedStringCreate(nil,s as CFString,attrs)!
 let l=CTLineCreateWithAttributedString(str)
 ctx.textPosition=CGPoint(x:x,y:H-fromTop);CTLineDraw(l,ctx)
}
func read(_ path:URL)->CGImage {
 guard let s=CGImageSourceCreateWithURL(path as CFURL,nil),let i=CGImageSourceCreateImageAtIndex(s,0,nil),i.width==720,i.height==720 else {fatalError("Source (path)")}
 return i
}
func png(_ image:CGImage,_ path:URL) {
 let d=CGImageDestinationCreateWithURL(path as CFURL,"public.png" as CFString,1,nil)!
 CGImageDestinationAddImage(d,image,nil);guard CGImageDestinationFinalize(d) else {fatalError("PNG")}
}
let durations=[60,60,60,90]
var timeline:[(Int,Int)]=[]
for (sp,count) in durations.enumerated(){for i in 0..<count{timeline.append((sp,20+i))}}
let out=folder.appendingPathComponent("TSG-canopy-comparison-"+lang+".mp4")
if pm.fileExists(atPath:out.path){try pm.removeItem(at:out)}
let writer=try AVAssetWriter(outputURL:out,fileType:.mp4);writer.shouldOptimizeForNetworkUse=true
let settings:[String:Any]=[AVVideoCodecKey:AVVideoCodecType.h264,AVVideoWidthKey:W,AVVideoHeightKey:H,
 AVVideoCompressionPropertiesKey:[AVVideoAverageBitRateKey:8_000_000,AVVideoExpectedSourceFrameRateKey:fps,AVVideoMaxKeyFrameIntervalKey:40,AVVideoProfileLevelKey:AVVideoProfileLevelH264HighAutoLevel]]
let input=AVAssetWriterInput(mediaType:.video,outputSettings:settings);input.expectsMediaDataInRealTime=false
let adaptor=AVAssetWriterInputPixelBufferAdaptor(assetWriterInput:input,sourcePixelBufferAttributes:[kCVPixelBufferPixelFormatTypeKey as String:kCVPixelFormatType_32BGRA,kCVPixelBufferWidthKey as String:W,kCVPixelBufferHeightKey as String:H,kCVPixelBufferCGImageCompatibilityKey as String:true,kCVPixelBufferCGBitmapContextCompatibilityKey as String:true])
guard writer.canAdd(input) else {fatalError("writer")};writer.add(input);guard writer.startWriting() else {fatalError("start")};writer.startSession(atSourceTime:.zero)
let samples=[0,20,59,60,90,119,120,150,179,180,220,269]
let dec=folder.appendingPathComponent("audit-"+lang);try pm.createDirectory(at:dec,withIntermediateDirectories:true)
for (idx,key) in timeline.enumerated() {
 while !input.isReadyForMoreMediaData{if writer.status == .failed {fatalError("writer failed")};Thread.sleep(forTimeInterval:0.002)}
 autoreleasepool {
  var b:CVPixelBuffer?;guard CVPixelBufferPoolCreatePixelBuffer(nil,adaptor.pixelBufferPool!,&b)==kCVReturnSuccess,let buf=b else {fatalError("buffer")}
  CVPixelBufferLockBaseAddress(buf,[])
  let ctx=CGContext(data:CVPixelBufferGetBaseAddress(buf),width:W,height:H,bitsPerComponent:8,bytesPerRow:CVPixelBufferGetBytesPerRow(buf),space:space,bitmapInfo:CGImageAlphaInfo.premultipliedFirst.rawValue | CGBitmapInfo.byteOrder32Little.rawValue)!
  let (sp,i)=key
  fill(ctx,dark,rect(0,0,W,H))
  let texts=lang != "clean"
  if texts {
   label(ctx,lang=="ja" ? "樹形共有幾何":"Tree Sharing Geometry",42,57,32,muted)
   label(ctx,lang=="ja" ? namesJA[sp]:namesEN[sp],42,117,50,ink,true)
   label(ctx,lang=="ja" ? "粗密配置・27 m／同一風位相":"Authored crown · 27 m · matched wind phase",42,153,29,muted)
   label(ctx,String(format:"%02d / 04",sp+1),910,57,26,muted)
  }
  let panels=[(42,205),(554,205),(42,750),(554,750)]
  for j in 0..<4 {
   let (x,y)=panels[j]
   if texts {label(ctx,(lang=="ja" ? labelsJA:labelsEN)[j],x,y-9,j==3 ? 30:32,j==0 ? ink:muted)}
   let source=folder.appendingPathComponent("render-data/"+species[sp]+"/patch-native/motion/"+String(format:"%@_%04d.png",modes[j],i))
   let im=read(source)
   let crop=im.cropping(to:CGRect(x:140,y:140,width:440,height:440))!
   ctx.interpolationQuality = .high
   ctx.draw(crop,in:rect(x,y,484,484))
  }
  if texts {
   fill(ctx,rgb(0.28,0.37,0.40),rect(42,1265,996,2))
   let notes=(lang=="ja" ? notesJA:notesEN)[sp]
   for (line,s) in notes.enumerated(){label(ctx,s,42,1306+line*43,lang=="ja" ? 32:34,(sp==3 && line==1) ? pale:ink,line==1)}
  }
  if samples.contains(idx){png(ctx.makeImage()!,dec.appendingPathComponent(String(format:"source_%04d.png",idx)))}
  CVPixelBufferUnlockBaseAddress(buf,[])
  guard adaptor.append(buf,withPresentationTime:CMTime(value:Int64(idx),timescale:fps)) else {fatalError("append")}
 }
 if idx%60==0 {print("COMPOSE \(lang) \(idx)/\(timeline.count)")}
}
input.markAsFinished();let sem=DispatchSemaphore(value:0);writer.finishWriting{sem.signal()};sem.wait()
guard writer.status == .completed else {fatalError("encode: \(String(describing:writer.error))")}
let asset=AVURLAsset(url:out),tracks=asset.tracks(withMediaType:.video)
let track=tracks[0],desc=track.formatDescriptions.first as! CMFormatDescription
let codec=CMFormatDescriptionGetMediaSubType(desc)
let code=String(bytes:[UInt8(codec>>24),UInt8((codec>>16)&255),UInt8((codec>>8)&255),UInt8(codec&255)],encoding:.ascii)!
guard tracks.count==1,asset.tracks(withMediaType:.audio).isEmpty,track.naturalSize.width==Double(W),track.naturalSize.height==Double(H),abs(asset.duration.seconds-13.5)<0.051,abs(track.nominalFrameRate-20)<0.001,code=="avc1" else {fatalError("verify")}
print("VERIFY \(lang) codec=\(code) fps=\(track.nominalFrameRate) duration=\(asset.duration.seconds) size=\(W)x\(H) audio=0")
let generator=AVAssetImageGenerator(asset:asset);generator.appliesPreferredTrackTransform=true;generator.requestedTimeToleranceBefore = .zero;generator.requestedTimeToleranceAfter = .zero
for idx in samples{
 let image=try generator.copyCGImage(at:CMTime(value:Int64(idx),timescale:fps),actualTime:nil)
 png(image,dec.appendingPathComponent(String(format:"decoded_%04d.png",idx)))
}
print("DECODED \(samples.count)")
