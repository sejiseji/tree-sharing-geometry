use std::{fs,io::{self}};
type V=[f32;3];
type Q=[i128;4];
fn mul(a:Q,b:Q)->Q{let [w,x,y,z]=a;let [s,t,u,v]=b;[w*s-x*t-y*u-z*v,w*t+x*s+y*v-z*u,w*u-x*v+y*s+z*t,w*v+x*u-y*t+z*s]}
fn conj(a:Q)->Q{[a[0],-a[1],-a[2],-a[3]]}
fn norm(a:Q)->i128{a.iter().map(|x|x*x).sum()}
fn rot(q:Q,p:[i128;3])->[i128;3]{let n=norm(q);let r=mul(mul(q,[0,p[0],p[1],p[2]]),conj(q));assert_eq!(r[0],0);assert!(r[1..].iter().all(|x|x%n==0));[r[1]/n,r[2]/n,r[3]/n]}
fn read4(b:&[u8],i:&mut usize)->[u8;4]{let p=b[*i..*i+4].try_into().unwrap();*i+=4;p}
fn u32r(b:&[u8],i:&mut usize)->usize{u32::from_le_bytes(read4(b,i)) as usize}
fn f32r(b:&[u8],i:&mut usize)->f32{f32::from_le_bytes(read4(b,i))}
fn v3(b:&[u8],i:&mut usize)->V{[f32r(b,i),f32r(b,i),f32r(b,i)]}
fn source_points(b:&[u8])->Vec<V>{
 assert_eq!(&b[..6],b"TSGO02");let mut i=6;let nt=u32r(b,&mut i);let nb=u32r(b,&mut i);let nv=u32r(b,&mut i);let _nf=u32r(b,&mut i);i+=1;
 for _ in 0..nt {let _n=u32r(b,&mut i);let nf=u32r(b,&mut i);for _ in 0..nf{let k=b[i] as usize;i+=1+4*k;}}
 i+=2*nb;(0..nv).map(|_|v3(b,&mut i)).collect()
}
fn apply(p:V,q:&[f32;12])->V{std::array::from_fn(|i|{
 let j=i*3; (((q[j] as f64*p[0] as f64+q[j+1] as f64*p[1] as f64)+q[j+2] as f64*p[2] as f64)+q[9+i] as f64) as f32
})}
fn dist2(a:V,b:V)->f64{(0..3).map(|i|{let x=a[i] as f64-b[i] as f64;x*x}).sum()}
fn pose_quality(q:&[f32;12])->(f64,f64){
 let a: [[f64;3];3]=std::array::from_fn(|i|std::array::from_fn(|j|q[3*i+j] as f64));
 let mut error=0.0f64;
 for i in 0..3{for j in 0..3{let dot:f64=(0..3).map(|k|a[i][k]*a[j][k]).sum();error=error.max((dot-if i==j{1.0}else{0.0}).abs());}}
 let det=a[0][0]*(a[1][1]*a[2][2]-a[1][2]*a[2][1])-a[0][1]*(a[1][0]*a[2][2]-a[1][2]*a[2][0])+a[0][2]*(a[1][0]*a[2][1]-a[1][1]*a[2][0]);
 (error,det)
}
fn decode_proxy(b:&[u8],src:&[V],eps:f64)->(Vec<V>,usize,f64,f64){
 assert_eq!(&b[..6],b"TSGOR1");let mut i=6;let n=u32r(b,&mut i);assert_eq!(n*15,src.len());
 let mut out:Vec<V>=Vec::with_capacity(src.len());let mut direct=Vec::new();let mut accepted=0;let mut maximum=0.0f64;let mut orth=0.0f64;
 for j in 0..n {
  let mode=b[i];i+=1;let mut v:Vec<V>;
  match mode {
   0=>{v=(0..15).map(|_|v3(b,&mut i)).collect();assert_eq!(v,&src[j*15..(j+1)*15]);direct.push(true);},
   1=>{let k=u32r(b,&mut i);assert!(k<j&&direct[k]);let q:[f32;12]=std::array::from_fn(|_|f32r(b,&mut i));let (o,det)=pose_quality(&q);assert!(o<0.000002&&(det-1.0).abs()<0.000002);orth=orth.max(o);
       v=vec![v3(b,&mut i),v3(b,&mut i)];for p in &out[k*15+2..(k+1)*15]{v.push(apply(*p,&q));}accepted+=1;direct.push(false);},
   _=>panic!("bad mode")
  }
  assert_eq!(&v[..2],&src[j*15..j*15+2]);
  for (a,b) in v.iter().zip(&src[j*15..(j+1)*15]){let e=dist2(*a,*b);assert!(e<=eps*eps);maximum=maximum.max(e);}
  out.append(&mut v);
 }
 assert_eq!(i,b.len());(out,accepted,maximum.sqrt(),orth)
}
fn main()->io::Result<()>{
 let fixtures=fs::read_to_string("results/controlled.tsv")?;let mut points=0;
 for line in fixtures.lines(){let a:Vec<i128>=line.split('\t').map(|x|x.parse().unwrap()).collect();assert_eq!(a.len(),13);
 let q:Q=a[..4].try_into().unwrap();let p=a[4..7].try_into().unwrap();let t:[i128;3]=a[7..10].try_into().unwrap();let out=rot(q,p);
 assert_eq!(rot(q.map(|x|-x),p),out);assert_eq!(rot(conj(q),out),p);
 for i in 0..3{assert_eq!(out[i]+t[i],a[10+i]);}points+=1;}
 let a=[1,1,0,0];let b=[1,0,1,0];let p=[7,11,13];assert_ne!(rot(mul(a,b),p),rot(mul(b,a),p));assert_eq!(rot(mul(a,b),p),rot(a,rot(b,p)));
 let src=source_points(&fs::read("source/leaf.tsgo")?);let blob=fs::read("results/leaf_group_proxy.bin")?;
 let (out,n,max,orth)=decode_proxy(&blob,&src,0.001);
 // Reject damaged streams in isolated memory. Catch panics as verifier failure.
 let hook=std::panic::take_hook();std::panic::set_hook(Box::new(|_|{}));
 let mut bad=blob.clone();bad[10]=2;
 assert!(std::panic::catch_unwind(||decode_proxy(&bad,&src,0.001)).is_err());
 assert!(std::panic::catch_unwind(||decode_proxy(&blob[..blob.len()-1],&src,0.001)).is_err());
 let mut bad=blob.clone();bad.push(0);
 assert!(std::panic::catch_unwind(||decode_proxy(&bad,&src,0.001)).is_err());
 let mut c=10;while blob[c]==0{c+=181;}assert_eq!(blob[c],1);
 let mut bad=blob.clone();bad[c+1..c+5].copy_from_slice(&u32::MAX.to_le_bytes());
 assert!(std::panic::catch_unwind(||decode_proxy(&bad,&src,0.001)).is_err());
 let mut bad=blob.clone();bad[c+5+48..c+5+52].copy_from_slice(&99.0f32.to_le_bytes());
 assert!(std::panic::catch_unwind(||decode_proxy(&bad,&src,0.001)).is_err());
 let mut bad=blob.clone();for j in 0..3{let o=c+5+j*4;let x=f32::from_le_bytes(bad[o..o+4].try_into().unwrap());bad[o..o+4].copy_from_slice(&(-x).to_le_bytes());}
 assert!(std::panic::catch_unwind(||decode_proxy(&bad,&src,0.001)).is_err());
 std::panic::set_hook(hook);println!("6 malformed/corrupt records refused (mode, truncated, trailing, ref, port, reflection).");
 let py=fs::read("results/leaf_proxy.f32")?;let mut i=0;for p in &out {assert_eq!(*p,v3(&py,&mut i));}assert_eq!(i,py.len());
 println!("Independent Rust PASS: {points} exact quaternion positions; {} reconstructed vertices, {n} accepted records; max displacement {max:.12} m; max row orthogonality error {orth:.12}; raw positions {} bytes; actual encoded {} bytes",out.len(),src.len()*12,blob.len());
 for mm in [2,4] {
  let path=format!("results/leaf_group_proxy_{}mm.bin",mm);let blob=fs::read(path)?;
  let (out,n,max,orth)=decode_proxy(&blob,&src,(mm as f64)/1000.0);
  let py=fs::read(format!("results/leaf_proxy_{}mm.f32",mm))?;let mut i=0;
  for p in &out{assert_eq!(*p,v3(&py,&mut i));}assert_eq!(i,py.len());
  println!("{}mm independent: {} accepted records, error {:.12}m, orthogonality {:.12}, encoded {} bytes",mm,n,max,orth,blob.len());
 }
 Ok(())
}
