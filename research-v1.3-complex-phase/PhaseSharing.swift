import Foundation
import Darwin
// Two scalar group-motion channels from the existing shader. The common temporal factor
// can be reused only by inputs with identical declared angular frequency and clock.
struct Phase { let offset: Double; let s: Double; let c: Double; let channel: Int }
let fs=[2.12,2.12*0.81]
let csv=try String(contentsOfFile:CommandLine.arguments[1],encoding:.utf8)
let raw=csv.components(separatedBy:CharacterSet.newlines).filter{!$0.isEmpty}.dropFirst().map{$0.split(separator:",")}
let centers=raw.map{(Double($0[2])!,Double($0[3])!)}
precondition(centers.count==268,"unexpected/empty group snapshot")
func build(_ copies:Int)->[Phase] {
 var a=[Phase]();a.reserveCapacity(centers.count*copies*2)
 for i in 0..<copies {
  let wx=Double(i%16)*5.5,wz=Double(i/16)*5.5
  for (x,y) in centers {
   let phi=(x+wx)*0.61+(-y+wz)*0.49
   for k in 0..<2 {
    let p=k==0 ? phi : phi*0.81+1.2
    a.append(Phase(offset:p,s:sin(p),c:cos(p),channel:k))
   }
  }
 }
 return a
}
@inline(never) func direct(_ a:[Phase],_ t:Double,_ out:inout [Double]) {
 for i in a.indices {let p=a[i];out[i]=sin(fs[p.channel]*t+p.offset)}
}
@inline(never) func shared(_ a:[Phase],_ t:Double,_ out:inout [Double]) {
 let u=fs.map{(sin($0*t),cos($0*t))}
 for i in a.indices {let p=a[i];let (s,c)=u[p.channel];out[i]=s*p.c+c*p.s}
}
func measure(_ a:[Phase],_ adaptive:Bool,_ frames:Int)->(Double,Double) {
 var out=Array(repeating:0.0,count:a.count),total=0.0
 let start=DispatchTime.now().uptimeNanoseconds
 for i in 0..<frames {
  let t=Double(i)/60.0
  if adaptive {shared(a,t,&out)} else {direct(a,t,&out)}
  // Consume outputs every frame to prevent eliminating the work.
  for v in out {total+=v}
 }
 return (Double(DispatchTime.now().uptimeNanoseconds-start)/1e6,total)
}
var measurements=[[String:Any]](), checks=[[String:Any]]()
for copies in [1,16,64,256] {
 let st=DispatchTime.now().uptimeNanoseconds;let a=build(copies);let setup=Double(DispatchTime.now().uptimeNanoseconds-st)/1e6
 var x=Array(repeating:0.0,count:a.count),y=x
 var maxError=0.0,checked=0
 for i in 0..<240 {
  let t=Double(i)/60
  direct(a,t,&x);shared(a,t,&y)
  for j in x.indices{maxError=max(maxError,abs(x[j]-y[j]));checked+=1}
 }
 precondition(maxError<1e-10)
 var drift=[[String:Double]]()
 for t in [60.0,600.0,86400.0,1e9,1e12,1e16] {
  direct(a,t,&x);shared(a,t,&y)
  var e=0.0
  for j in x.indices{e=max(e,abs(x[j]-y[j]))}
  drift.append(["time":t,"maxDifference":e])
 }
 checks.append(["copies":copies,"scalarCount":a.count,"checked":checked,"maxShortTimeDifference":maxError,"longTimeDifference":drift])
 // Full arrays + checksum in both modes, preparation recorded separately.
 let frames=240
 _=measure(a,false,10);_=measure(a,true,10)
 var baseline=[Double](),cached=[Double](),maxChecksumDelta=0.0
 for order in [[false,true],[true,false],[false,true]] {
  var sum=[Double]()
  for m in order {let (ms,d)=measure(a,m,frames);if m {cached.append(ms)}else{baseline.append(ms)};sum.append(d)}
  maxChecksumDelta=max(maxChecksumDelta,abs(sum[0]-sum[1]))
 }
 measurements.append(["copies":copies,"scalarCount":a.count,"setup_ms":setup,"frames":frames,"direct_ms":baseline,"shared_ms":cached,"checksumDelta":maxChecksumDelta])
}
let result:[String:Any]=["groups":centers.count,"frequencyChannels":fs,"checks":checks,"benchmark":measurements,"scope":"CPU scalar group wind only; not shader or FPS; whole output traversal included; fixed group/world positions"]
let bytes=try JSONSerialization.data(withJSONObject:result,options:[.prettyPrinted,.sortedKeys])
try bytes.write(to:URL(fileURLWithPath:CommandLine.arguments[2]))
print("PASS",centers.count,"groups",checks.map{$0["checked"]!})
