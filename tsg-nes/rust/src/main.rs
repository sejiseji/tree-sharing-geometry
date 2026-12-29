use std::collections::BTreeMap;
fn settlement(s:u64,w:&[u64])->(Vec<(u64,u64)>,u64){
 let total=w.iter().sum::<u64>();let used=s.min(total);
 if total==0{return (vec![(0,1);w.len()],s)}
 (w.iter().map(|n|(n*used,total)).collect(),s-used)
}
fn main(){
 for path in std::env::args().skip(1){
  let input=std::fs::read_to_string(&path).unwrap();let mut cols=BTreeMap::<(i64,i64),u64>::new();let mut count=0;let mut grants=0;
  for line in input.lines(){
   let p:Vec<i64>=line.split(',').map(|x|x.parse().unwrap()).collect();
   let (kind,x,y,_z,s,r)=(p[0],p[1],p[2],p[3],p[4] as u64,p[5] as u64);
   if kind==0 {let rem=*cols.get(&(x,y)).unwrap_or(&1000);assert_eq!(s,rem);cols.insert((x,y),r);}
   let claims:Vec<_>=p[6..].chunks_exact(4).collect();let demand:Vec<_>=claims.iter().map(|c|c[1] as u64).collect();let (alloc,left)=settlement(s,&demand);
   assert_eq!(left,r);
   for (c,(n,d)) in claims.iter().zip(alloc){
    assert_eq!(n*(c[3] as u64),(c[2] as u64)*d);assert!(n<=c[1] as u64*d);
    grants+=1;
   }count+=1;
  }
  println!("PASS {path}: {count} cells, {grants} rational allocations, {} light columns",cols.len());
 }
}
#[cfg(test)]
mod tests{
 use super::*;
 #[test] fn all_small(){for s in 0..10{for a in 0..10{for b in 0..10{for c in 0..5{let (g,left)=settlement(s,&[a,b,c]);assert_eq!(left,s-s.min(a+b+c));let den= g[0].1;assert_eq!(g.iter().map(|x|x.0).sum::<u64>(),(s-left)*den);if a==b{assert_eq!(g[0],g[1])}}}}}}
 #[test] fn removed_contender(){assert_eq!(settlement(1,&[1,1]),(vec![(1,2),(1,2)],0));assert_eq!(settlement(1,&[1]),(vec![(1,1)],0));}
 #[test] fn vertical(){let (_,rem)=settlement(1000,&[1000]);assert_eq!(settlement(rem,&[400]),(vec![(0,400)],0));}
}
