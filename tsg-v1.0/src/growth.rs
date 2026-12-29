//! A bounded integer token model, not plant physiology.
use crate::*;
use std::collections::BTreeMap;
#[derive(Debug,Clone,Copy,PartialEq,Eq)]
pub struct Env {pub wet_left:u8,pub wet_right:u8,pub light_left:u8,pub light_right:u8}
impl Env {
    fn wet(self,p:V)->u8{if p[0]<0{self.wet_left}else{self.wet_right}}
    fn light(self,p:V)->u8{if p[0]<0{self.light_left}else{self.light_right}}
}
#[derive(Debug,Clone,PartialEq,Eq)]
pub struct Ledger{pub offered:u64,pub used:u64,pub unused:u64,pub root_demand:u64,pub crown_demand:u64}
#[derive(Debug,Clone,PartialEq,Eq,PartialOrd,Ord)]
struct Key {state:Local,budget:u8,signal:u8}
#[derive(Debug)]
pub struct Step{pub tree:Tree,pub ledger:Ledger,pub evaluations:usize,pub requests:usize}
fn request(l:&Local,budget:u8,signal:u8)->Key{Key{state:l.clone(),budget,signal}}
fn rule(k:&Key)->Tree{
    let mut l=k.state.clone();let mut children=vec![];
    // No growth at collar or without 2 tokens. All spent tokens are explicitly accounted for.
    if k.budget>=2 && k.signal>0 {
        l.age=l.age.saturating_add(1);
        let sign=if l.side==Side::Root{-1}else{1};
        let width=if k.signal>=4{2}else{1};
        let radius=(l.radius/2).max(1);
        children.push(node(l.side,[width,sign*2,0],1,radius,vec![]));
        if k.budget>=4{children.push(node(l.side,[width,sign*2,0],3,radius,vec![]));}
    }
    Tree{local:l,children}
}
fn get_mut<'a>(t:&'a mut Tree,path:&[usize])->Result<&'a mut Tree,&'static str>{
    if let Some((&i,rest))=path.split_first(){get_mut(t.children.get_mut(i).ok_or("bad path")?,rest)}else{Ok(t)}
}
pub fn step(t:&Tree,env:Env,share:bool)->Result<Step,&'static str>{
    if [env.wet_left,env.wet_right,env.light_left,env.light_right].iter().any(|&x|x>8){return Err("environment range")}
    let all=direct(t)?;
    if all.len()>20_000{return Err("growth budget")}
    let offered=all.iter().filter(|s|s.terminal&&s.side==Side::Root).map(|s|u64::from(env.wet(s.end))).sum::<u64>();
    let mut r=vec![];let mut c=vec![];
    for s in all.iter().filter(|s|s.terminal&&s.side!=Side::Collar){
        let signal=if s.side==Side::Root{env.wet(s.end)}else{env.light(s.end)};
        // Demand is 0, 2 or 4 tokens; no odd allocation or invisible spent tokens.
        let demand:u8=if signal>=4{4}else if signal>0{2}else{0};
        if s.side==Side::Root{r.push((s,signal,demand))}else{c.push((s,signal,demand))}
    }
    let root_demand=r.iter().map(|x|u64::from(x.2)).sum();
    let crown_demand=c.iter().map(|x|u64::from(x.2)).sum();
    let mut remainder=offered;let mut out=t.clone();
    let mut memo=BTreeMap::new();let mut evaluations=0;let mut requests=0;
    // Deterministic interleaving of root and crown occurrences. Each path is visited once.
    for i in 0..r.len().max(c.len()){
        for (s,signal,demand) in r.get(i).into_iter().chain(c.get(i)){
            let budget=((*demand as u64).min(remainder)/2*2) as u8;
            remainder-=u64::from(budget);
            let old=get_mut(&mut out,&s.path)?;
            let key=request(&old.local,budget,*signal);
            let next=if share{if let Some(v)=memo.get(&key){Tree::clone(v)}else{evaluations+=1;let v=rule(&key);memo.insert(key,v.clone());v}}else{evaluations+=1;rule(&key)};
            requests+=1;
            *old=next;
        }
    }
    direct(&out)?;
    Ok(Step{tree:out,ledger:Ledger{offered,used:offered-remainder,unused:remainder,root_demand,crown_demand},evaluations,requests})
}
#[cfg(test)] mod tests{
 use super::*;
 #[test]fn equality_and_conservation(){for depth in 0..5{for wet in 0..=8{for light in 0..=8{
    let t=symmetric(depth);let e=Env{wet_left:wet,wet_right:8-wet,light_left:light,light_right:8-light};
    let a=step(&t,e,false).unwrap();let b=step(&t,e,true).unwrap();assert_eq!(a.tree,b.tree);assert_eq!(a.ledger,b.ledger);assert_eq!(b.ledger.offered,b.ledger.used+b.ledger.unused);assert!(b.ledger.used<=b.ledger.root_demand+b.ledger.crown_demand);assert!(b.evaluations<=b.requests);
 }}}}
 #[test]fn dry_no_growth(){let t=symmetric(3);let e=Env{wet_right:0,wet_left:0,light_left:8,light_right:8};let b=step(&t,e,true).unwrap();assert_eq!(b.tree,t);assert_eq!(b.ledger.used,0);}
 #[test]fn identical_shape_not_equal_growth_context(){let t=symmetric(3);
  let a=step(&t,Env{wet_left:8,wet_right:8,light_left:0,light_right:0},true).unwrap();
  let b=step(&t,Env{wet_left:8,wet_right:8,light_left:8,light_right:8},true).unwrap();
  assert_ne!(a.tree,b.tree);assert_ne!(a.ledger.crown_demand,b.ledger.crown_demand);}
 #[test]fn multistep_switch(){let mut a=symmetric(2);let mut b=a.clone();for i in 0..5{let e=Env{wet_left:i,wet_right:8-i,light_left:8-i,light_right:i};let x=step(&a,e,false).unwrap();let y=step(&b,e,true).unwrap();assert_eq!(x.tree,y.tree);assert_eq!(x.ledger,y.ledger);a=x.tree;b=y.tree;}}
 #[test]fn rejects_outside_env(){let t=symmetric(1);assert!(step(&t,Env{wet_left:9,wet_right:8,light_left:8,light_right:8},true).is_err());}
}
