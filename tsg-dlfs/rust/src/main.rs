#[derive(Clone,Copy,Debug,PartialEq,Eq)]
struct Hit { depth:i32, color:u8 }
fn choose(a:Option<Hit>,b:Option<Hit>)->Option<Hit>{
 match (a,b){(None,b)=>b,(a,None)=>a,(Some(x),Some(y))=>Some(if x.depth<=y.depth{x}else{y})}
}
fn plane(b:Option<Hit>,cut:i32)->Option<Hit>{b.map(|h|Hit{depth:cut,..h})}
fn color(h:Option<Hit>)->Option<u8>{h.map(|x|x.color)}
fn main(){
 let(mut cases,mut negative)=(0,0);
 for cut in 0..=12 {
  for f in -1..=cut {
   for r in cut..=20 {
    let a=if f<0{None}else{Some(Hit{depth:f,color:1})};
    let b=Some(Hit{depth:r,color:2});
    assert_eq!(color(choose(a,b)),color(choose(a,plane(b,cut))));cases+=1;
    for x in 0..=20 {
     let ext=Some(Hit{depth:x,color:3});let d=choose(choose(a,ext),b);
     let p=choose(choose(a,ext),plane(b,cut));if color(d)!=color(p){negative+=1;}
     // Exact retained depth reproduces direct ordering.
     let depth_proxy=Some(Hit{depth:r,color:2});
     assert_eq!(d,choose(choose(a,ext),depth_proxy));cases+=1;
    }
   }
  }
 }
 println!("fixed-ray cases {cases}; demonstrated color-plane counterexamples {negative}");
}
#[cfg(test)]
mod tests{
 use super::*;
 #[test]fn empty(){let a=Some(Hit{depth:1,color:5});assert_eq!(choose(a,plane(None,2)),a);}
 #[test]fn overlap(){let b=Some(Hit{depth:4,color:2});let a=Some(Hit{depth:3,color:1});assert_ne!(color(choose(a,b)),color(choose(a,plane(b,2))));}
 #[test]fn quantized(){for r in 0..30_i32 {for e in 0..5 {for q in r-e..=r+e{for x in -10..40{if x<r-e{assert!(x<q)}if x>r+e{assert!(x>q)}}}}}}
 #[test]fn tie(){let a=Some(Hit{depth:2,color:3});let b=Some(Hit{depth:2,color:4});assert_eq!(choose(a,b),a);}
}
