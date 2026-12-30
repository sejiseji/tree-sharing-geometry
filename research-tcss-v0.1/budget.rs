// Numerical directional width quadrature, not exact continuum integration.
use std::fs;
fn estimate(points:&[[f64;3]], keys:&[[u8;4]], n:usize)->Vec<f64>{
 const N:usize=37; // 0 season, 1 daylight, 2..4 private tree, 5..36 shade region
 let mut acc=[0.;N];
 for k in 0..n {
  let z=1.-2.*(k as f64+0.5)/n as f64;let az=k as f64*std::f64::consts::PI*(3.-5f64.sqrt());
  let rad=(1.-z*z).sqrt();let u=[rad*az.cos(),rad*az.sin(),z];
  let mut lo=[f64::INFINITY;N];let mut hi=[f64::NEG_INFINITY;N];
  for (p,key) in points.iter().zip(keys){
   let v=p[0]*u[0]+p[1]*u[1]+p[2]*u[2];
   let mut upd=|i:usize|{lo[i]=lo[i].min(v);hi[i]=hi[i].max(v);};
   upd(1);upd(5+key[3]as usize);
   if key[0]==1{upd(0);upd(2+key[2]as usize);}
  }
  for i in 0..N{if lo[i].is_finite(){acc[i]+=hi[i]-lo[i];}}
 }
 acc.iter().map(|x|2.*x/n as f64).collect()
}
fn main(){
 let data=fs::read("results/pointpos.bin").unwrap();let keys:Vec<[u8;4]>=fs::read("results/facekeys.bin").unwrap().chunks_exact(4).map(|x|x.try_into().unwrap()).collect();
 let pts:Vec<[f64;3]>=data.chunks_exact(12).map(|p|[f32::from_le_bytes(p[0..4].try_into().unwrap())as f64,f32::from_le_bytes(p[4..8].try_into().unwrap())as f64,f32::from_le_bytes(p[8..12].try_into().unwrap())as f64]).collect();
 assert_eq!(pts.len(),keys.len());
 for n in [96,384]{let w=estimate(&pts,&keys,n);let cost=|i:usize|w[i]*if i==1{3f64.log2()}else{8.};
 println!("directions {n}: season W3={:.5}, daylight W3={:.5}, individual W3={:?}, all factor cost={:.5} m bit",w[0],w[1],&w[2..5],(0..37).map(cost).sum::<f64>());
 println!("shade W3 {:?}", &w[5..]);}
}
