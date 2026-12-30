use std::collections::BTreeMap;
type Cell=(i64,i64,i64);
type Key=(i64,i64,i64,i64);
struct Organ { parent:i32,slot:usize,n:usize,soil:bool,leaf:bool,cells:Vec<Cell> }
fn incoming(col:&BTreeMap<(i64,i64),BTreeMap<i64,i64>>,x:i64,y:i64,z:i64)->i64{
 let shade=col.get(&(x,y)).map(|t|t.iter().filter(|(h,_)|**h>z).map(|(_,v)|*v).sum()).unwrap_or(0);
 (1000-shade).max(0)
}
fn supply((soil,x,y,z):Key,col:&BTreeMap<(i64,i64),BTreeMap<i64,i64>>,t:usize)->usize{
 if soil==1 {
  if (12..44).contains(&t)&&(-2..=1).contains(&x)&&(-2..=2).contains(&y){return 0;}
  let s=(75.+28.*((x as f64)*0.53+(y as f64)*0.31).sin()+17.*((y as f64)*0.69-(z as f64)*0.5).cos()).round().max(20.) as usize;
  return (s/12).max(2)
 }
 (8+incoming(col,x,y,z)/50) as usize
}
fn eligible(i:usize,o:&Organ,e:&[usize])->bool{
 e[i]<o.n&&(o.parent<0||e[o.parent as usize]>=(o.slot+1).max(2))
}
fn choose(ids:&mut Vec<usize>,wait:&[usize],cap:usize)->Vec<usize>{
 ids.sort_by_key(|i|(wait[*i],*i));ids.iter().take(cap).copied().collect()
}
fn main(){
 let catalog=std::fs::read_to_string("../results/catalog.csv").unwrap();
 let organs:Vec<Organ>=catalog.lines().map(|l|{
  let v:Vec<i64>=l.split(',').map(|x|x.parse().unwrap()).collect();
  let cells=v[6..].chunks_exact(3).map(|c|(c[0],c[1],c[2])).collect::<Vec<_>>();
  assert_eq!(cells.len(),v[2] as usize);
  Organ{parent:v[0] as i32,slot:v[1].max(0) as usize,n:v[2] as usize,soil:v[3]==1,leaf:v[4]==1,cells}
 }).collect();
 let mut e=vec![0usize;organs.len()];let mut wait=vec![usize::MAX;organs.len()];
 for (i,o) in organs.iter().enumerate(){assert!(o.parent<i as i32);if o.parent<0{e[i]=2;}}
 let traces=std::fs::read_to_string("../results/grants.csv").unwrap();let mut steps=0;
 for (t,line) in traces.lines().enumerate(){
  let expected:Vec<usize>=if line.is_empty(){vec![]}else{line.split(',').map(|x|x.parse().unwrap()).collect()};
  let mut col:BTreeMap<(i64,i64),BTreeMap<i64,i64>>=BTreeMap::new();
  for (i,o) in organs.iter().enumerate(){if o.leaf&&e[i]>0 {let(x,y,z)=o.cells[e[i]-1];*col.entry((x,y)).or_default().entry(z).or_default()+=e[i] as i64;}}
  let mut groups:BTreeMap<Key,Vec<usize>>=BTreeMap::new();
  for (i,o) in organs.iter().enumerate(){if eligible(i,o,&e){if wait[i]==usize::MAX {wait[i]=t;}let(x,y,z)=o.cells[e[i]];groups.entry((o.soil as i64,x,y,z)).or_default().push(i);}}
  let mut got=vec![];
  for (k,mut ids) in groups {let cap=supply(k,&col,t);let g=choose(&mut ids,&wait,cap);assert!(g.len()<=cap);got.extend(g);}
  got.sort_unstable();assert_eq!(got,expected,"tick {t}");
  steps+=got.len();
  for i in got{assert!(eligible(i,&organs[i],&e));/* Actual snapshot eligibility already checked before commit by group formation. */e[i]+=1;wait[i]=if e[i]==organs[i].n{usize::MAX}else{t+1};}
 }
 assert!(e.iter().zip(&organs).all(|(n,o)|*n==o.n));
 println!("PASS {} organs, {} ordered grants, {} ticks",e.len(),steps,traces.lines().count());
}
#[cfg(test)]mod tests{
 use super::*;
 #[test]fn stable_order(){let mut a=vec![3,2,1,0];let b=choose(&mut a,&[0,0,0,0],2);assert_eq!(b,vec![0,1]);}
 #[test]fn no_growth_before_parent(){let o=Organ{parent:0,slot:3,n:5,soil:false,leaf:false,cells:vec![]};assert!(!eligible(1,&o,&[3,0]));assert!(eligible(1,&o,&[4,0]));}
 #[test]fn drought(){let c=BTreeMap::new();assert_eq!(supply((1,0,0,-1),&c,20),0);assert!(supply((1,0,0,-1),&c,44)>0);assert!(supply((1,4,0,-1),&c,20)>0);}
}
