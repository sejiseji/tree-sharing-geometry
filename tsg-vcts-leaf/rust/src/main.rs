use std::time::Instant;
#[derive(Debug,Clone,Copy,PartialEq,Eq)]
enum Lod { Near, Mid, Far }
fn bound(c:[f64;3],r:f64,d:f64,f:f64,clip:f64)->f64 {
 if c.iter().any(|x|!x.is_finite())||![r,d,f,clip].iter().all(|x|x.is_finite())||r<0.||d<0.||f<=0.||clip<=0. {return f64::INFINITY;}
 let z=c[2]-r;
 if z<=clip {return f64::INFINITY;}
 let m=c[0].abs().max(c[1].abs())+r;
 f*d*(1./z+m/(z*z))
}
fn select(p:Lod,u:f64)->Lod {
 if !u.is_finite()||u<0. {return Lod::Near;}
 match p {
 Lod::Near=>if u<=1.7{Lod::Far}else if u<=6.{Lod::Mid}else{Lod::Near},
 Lod::Mid=>if u>8.{Lod::Near}else if u<=1.7{Lod::Far}else{Lod::Mid},
 Lod::Far=>if u>8.{Lod::Near}else if u>2.5{Lod::Mid}else{Lod::Far}
 }
}
fn main(){
 let filename=std::env::args().nth(1).expect("catalog csv");
 let s=std::fs::read_to_string(filename).unwrap();
 let cat:Vec<Vec<f64>>=s.lines().map(|l|l.split(',').map(|v|v.parse().unwrap()).collect()).collect();
 let mut times=vec![];let mut states=vec![Lod::Near;cat.len()];let mut counts=[0usize;3];
 for k in 0..1000 {
  let z=14.+(k as f64)*0.4;let focal=960./(2.*(22.5f64.to_radians()).tan());
  let t=Instant::now();
  for (v,p) in cat.iter().zip(states.iter_mut()){
    *p=select(*p,bound([v[0],v[2]-4.6,z+v[1]],v[3],v[4],focal,0.1));
  }
  std::hint::black_box(&states);times.push(t.elapsed().as_nanos());for p in &states{counts[*p as usize]+=1;}
 }
 times.sort();println!("groups {} samples {} median_ns {} p95_ns {} classifications {:?}",cat.len(),times.len(),times[500],times[950],counts);
}
#[cfg(test)]
mod tests{
 use super::*;
 #[test] fn state_invariants(){for n in 0..20001 {let u=n as f64/1000.;for p in [Lod::Near,Lod::Mid,Lod::Far] {let x=select(p,u);assert!(x!=Lod::Far||u<=2.5);assert!(x!=Lod::Mid||u<=8.);if u>8.{assert_eq!(x,Lod::Near)} }}}
 #[test] fn bands(){for p in [Lod::Near,Lod::Mid,Lod::Far] {let mut state=p;for _ in 0..25{state=select(state,7.);assert_eq!(state,select(state,7.));} }assert_eq!(select(Lod::Near,7.),Lod::Near);assert_eq!(select(Lod::Mid,7.),Lod::Mid);assert_eq!(select(Lod::Far,2.2),Lod::Far);assert_eq!(select(Lod::Mid,2.2),Lod::Mid);}
 #[test] fn zoom(){let a=bound([0.,0.,100.],5.,0.4,200.,0.1);let b=bound([0.,0.,100.],5.,0.4,6000.,0.1);assert!(b>a);assert_eq!(select(Lod::Near,a),Lod::Far);assert_eq!(select(Lod::Far,b),Lod::Near);}
 #[test] fn singular(){for p in [Lod::Near,Lod::Mid,Lod::Far]{assert_eq!(select(p,bound([0.,0.,2.],2.,0.4,1000.,0.1)),Lod::Near);assert_eq!(select(p,bound([f64::NAN,0.,100.],5.,0.4,1000.,0.1)),Lod::Near);}}
 #[test] fn off_axis(){let a=bound([0.,0.,100.],5.,0.4,1000.,0.1);let b=bound([100.,0.,100.],5.,0.4,1000.,0.1);assert!(b>a);}
}
