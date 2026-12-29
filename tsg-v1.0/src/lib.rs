//! Finite ordered rooted tree geometry, with exact integer quarter-turn frames.
use std::collections::{BTreeMap,BTreeSet};
pub type V = [i64;3];
#[derive(Debug,Clone,Copy,PartialEq,Eq,PartialOrd,Ord)]
pub enum Side { Collar, Crown, Root }
#[derive(Debug,Clone,PartialEq,Eq,PartialOrd,Ord)]
pub struct Local {
    pub side: Side, pub delta: V, pub yaw: u8, pub radius: u32, pub age: u16,
}
#[derive(Debug,Clone,PartialEq,Eq)]
pub struct Tree { pub local: Local, pub children: Vec<Tree> }
#[derive(Debug,Clone,PartialEq,Eq,PartialOrd,Ord)]
struct Record { local: Local, children: Vec<usize> }
#[derive(Default,Debug)]
pub struct Bank { records: Vec<Record>, index: BTreeMap<Record,usize> }
#[derive(Debug,Clone,PartialEq,Eq)]
pub struct Section {pub path: Vec<usize>, pub side: Side, pub start: V,pub end: V,pub yaw:u8,pub radius:u32,pub age:u16,pub terminal:bool}
pub fn rot([x,y,z]:V,k:u8)->V { match k%4 {0=>[x,y,z],1=>[-z,y,x],2=>[-x,y,-z],_=>[z,y,-x]} }
fn add(a:V,b:V)->Result<V,&'static str>{
    Ok([a[0].checked_add(b[0]).ok_or("coordinate overflow")?,a[1].checked_add(b[1]).ok_or("coordinate overflow")?,a[2].checked_add(b[2]).ok_or("coordinate overflow")?])
}
fn section(l:&Local,p:V,k:u8,path:&[usize],terminal:bool)->Result<Section,&'static str>{
    if l.delta.iter().any(|x| !(-1_000_000..=1_000_000).contains(x)) || l.yaw>3 || l.radius==0 || l.radius>1_000_000 {return Err("invalid local")}
    if (l.side==Side::Collar)!=(l.delta==[0;3]) || (path.is_empty())!=(l.side==Side::Collar) {return Err("invalid collar/edge")}
    let yaw=(k+l.yaw)%4;
    let end=add(p,rot(l.delta,yaw))?;
    if l.side==Side::Crown && (p[1]<0 || end[1]<0) || l.side==Side::Root && (p[1]>0 || end[1]>0) {return Err("organ crosses soil")}
    Ok(Section {path:path.to_vec(),side:l.side,start:p,end,yaw,radius:l.radius,age:l.age,terminal})
}
pub fn direct(t:&Tree)->Result<Vec<Section>,&'static str>{
    fn walk(t:&Tree,p:V,k:u8,path:&mut Vec<usize>,parent:Option<&Local>,out:&mut Vec<Section>)->Result<(),&'static str>{
        if path.len()>64 || out.len()>=100_000 {return Err("budget")}
        if t.children.len()>32 {return Err("branch budget")}
        if let Some(q)=parent {if t.local.side==Side::Collar || (q.side!=Side::Collar && q.side!=t.local.side) || t.local.radius>q.radius {return Err("invalid organ link")}}
        let s=section(&t.local,p,k,path,t.children.is_empty())?;
        let (ep,yaw)=(s.end,s.yaw);out.push(s);
        for (i,c) in t.children.iter().enumerate(){path.push(i);walk(c,ep,yaw,path,Some(&t.local),out)?;path.pop();}
        Ok(())
    }
    let mut out=vec![]; walk(t,[0;3],0,&mut vec![],None,&mut out)?;Ok(out)
}
impl Bank {
    fn insert(&mut self,r:Record)->usize{
        if let Some(&id)=self.index.get(&r){return id}
        let id=self.records.len(); self.index.insert(r.clone(),id);self.records.push(r);id
    }
    fn intern(&mut self,t:&Tree)->usize{
        let children=t.children.iter().map(|c|self.intern(c)).collect();
        self.insert(Record{local:t.local.clone(),children})
    }
    pub fn encode(&mut self,t:&Tree)->Result<usize,&'static str>{direct(t)?;Ok(self.intern(t))}
    pub fn decode(&self,id:usize)->Result<Tree,&'static str>{
        fn go(b:&Bank,id:usize,depth:usize,n:&mut usize)->Result<Tree,&'static str>{
            if depth>64 || *n>=100_000{return Err("budget")} *n+=1;
            let r=b.records.get(id).ok_or("unknown id")?;
            let mut children=Vec::with_capacity(r.children.len());
            for &child in &r.children {if child>=id{return Err("bad DAG order")}children.push(go(b,child,depth+1,n)?);}
            Ok(Tree{local:r.local.clone(),children})
        }
        let t=go(self,id,0,&mut 0)?; direct(&t)?;Ok(t)
    }
    pub fn sections(&self,id:usize)->Result<Vec<Section>,&'static str>{
        fn go(b:&Bank,id:usize,p:V,k:u8,path:&mut Vec<usize>,par:Option<&Local>,out:&mut Vec<Section>)->Result<(),&'static str>{
            if path.len()>64 || out.len()>=100_000{return Err("budget")}
            let r=b.records.get(id).ok_or("unknown id")?;
            if let Some(q)=par{if r.local.side==Side::Collar || (q.side!=Side::Collar&&q.side!=r.local.side)||r.local.radius>q.radius{return Err("invalid organ link")}}
            let s=section(&r.local,p,k,path,r.children.is_empty())?;
            let (ep,yaw)=(s.end,s.yaw);out.push(s);
            for (i,&c) in r.children.iter().enumerate(){if c>=id{return Err("bad DAG order")}path.push(i);go(b,c,ep,yaw,path,Some(&r.local),out)?;path.pop();}
            Ok(())
        }
        let mut out=vec![];go(self,id,[0;3],0,&mut vec![],None,&mut out)?;Ok(out)
    }
    pub fn reachable(&self,id:usize)->Result<usize,&'static str>{
        let mut visited=BTreeSet::new();let mut q=vec![id];
        while let Some(i)=q.pop(){let r=self.records.get(i).ok_or("unknown id")?;if visited.insert(i){q.extend(r.children.iter().copied())}}
        Ok(visited.len())
    }
    pub fn allocated(&self)->usize{self.records.len()}
    // Path copying: edits never mutate interned records. Validate candidate before
    // returning its ID. Newly allocated records are rolled back on failure.
    pub fn replace(&mut self,id:usize,path:&[usize],replacement:Option<Tree>)->Result<usize,&'static str>{
        if path.len()>64{return Err("depth budget")}
        if self.records.get(id).ok_or("unknown id")?.local.side!=Side::Collar{return Err("not collar")}
        let mut parents=vec![]; let mut cursor=id;
        for &index in path{
            let r=self.records.get(cursor).ok_or("unknown id")?;
            parents.push((cursor,index));
            cursor=*r.children.get(index).ok_or("bad path")?;
        }
        if path.is_empty() && replacement.is_none(){return Err("cannot prune collar")}
        if let Some(ref t)=replacement{
            let mut stack=vec![(t,path.len())];let mut n=0;
            while let Some((u,depth))=stack.pop(){
                n+=1;if n>100_000||depth>64||u.children.len()>32{return Err("replacement budget")}
                stack.extend(u.children.iter().map(|c|(c,depth+1)));
            }
        }
        let before=self.records.len();
        let mut candidate=replacement.as_ref().map(|t|self.intern(t));
        for (parent,index) in parents.into_iter().rev(){
            let mut record=self.records[parent].clone();
            if let Some(c)=candidate{record.children[index]=c}else{record.children.remove(index);}
            candidate=Some(self.insert(record));
        }
        let candidate=candidate.ok_or("missing candidate")?;
        match self.sections(candidate) {
            Ok(_)=>Ok(candidate),
            Err(e)=>{while self.records.len()>before{
                let record=self.records.pop().unwrap();self.index.remove(&record);
            }Err(e)}
        }
    }
    pub fn record_on_path(&self,id:usize,path:&[usize])->Result<usize,&'static str>{
        let mut cursor=id;
        for &index in path{cursor=*self.records.get(cursor).ok_or("unknown id")?.children.get(index).ok_or("bad path")?;}
        self.records.get(cursor).ok_or("unknown id")?;Ok(cursor)
    }

}
pub fn node(side:Side,delta:V,yaw:u8,radius:u32,children:Vec<Tree>)->Tree{
    Tree{local:Local{side,delta,yaw,radius,age:0},children}
}
pub fn symmetric(depth:u8)->Tree{
    fn branch(side:Side,h:u8,yaw:u8)->Tree{
        let sign=if side==Side::Root{-1}else{1};
        let kids=if h==0{vec![]}else{vec![branch(side,h-1,1),branch(side,h-1,3)]};
        node(side,[i64::from(h)+1,sign*(i64::from(h)+1),0],yaw,u32::from(h)+1,kids)
    }
    node(Side::Collar,[0;3],0,100,vec![branch(Side::Crown,depth,0),branch(Side::Root,depth,0)])
}
#[cfg(test)] mod tests{
    use super::*;
    #[test]fn rotation_group(){for k in 0..4{for j in 0..4{assert_eq!(rot(rot([7,-2,4],k),j),rot([7,-2,4],(k+j)%4));}}}
    #[test]fn roundtrip(){for d in 0..7{let t=symmetric(d);let mut b=Bank::default();let id=b.encode(&t).unwrap();assert_eq!(b.decode(id).unwrap(),t);assert_eq!(b.sections(id).unwrap(),direct(&t).unwrap());}}
    #[test]fn occurrence_edit(){let t=symmetric(4);let mut b=Bank::default();let id=b.encode(&t).unwrap();
        let path=[0,0,0,0,0];let mut r=t.children[0].children[0].children[0].children[0].children[0].clone();r.local.delta[0]+=1;
        let next=b.replace(id,&path,Some(r)).unwrap();let old=b.sections(id).unwrap();let new=b.sections(next).unwrap();
        assert_eq!(old.iter().zip(&new).filter(|(a,z)|a!=z).count(),1);assert_eq!(old,direct(&t).unwrap());}
    #[test]fn prune_and_rejoin(){let t=symmetric(3);let mut b=Bank::default();let id=b.encode(&t).unwrap();let next=b.replace(id,&[0,0],None).unwrap();
        assert_eq!(b.sections(id).unwrap().len()-b.sections(next).unwrap().len(),7);assert_eq!(b.encode(&t).unwrap(),id);}
    #[test]fn rejects_invalid_local(){let mut t=symmetric(2);t.children[0].local.delta=[0,-10,0];let mut b=Bank::default();assert!(b.encode(&t).is_err());assert_eq!(b.allocated(),0);}
    #[test]fn rejects_wrong_side(){let mut t=symmetric(2);t.children[0].children[0].local.side=Side::Root;assert!(direct(&t).is_err());}
    #[test]fn rejects_zero_and_widening(){let mut t=symmetric(2);t.children[1].children[0].local.delta=[0;3];assert!(direct(&t).is_err());t=symmetric(2);t.children[1].children[0].local.radius=99;assert!(direct(&t).is_err());}
    #[test]fn rejects_invalid_edit_without_mutation(){let t=symmetric(2);let mut b=Bank::default();let id=b.encode(&t).unwrap();let n=b.allocated();assert!(b.replace(id,&[9],None).is_err());assert!(b.replace(id,&[],None).is_err());assert!(b.replace(id,&[0],Some(t.clone())).is_err());assert_eq!(b.allocated(),n);}
    #[test]fn path_copy_isolation(){
        let t=symmetric(6);let mut b=Bank::default();let id=b.encode(&t).unwrap();let old=b.allocated();
        let path=[0,0,0,0,0,0,0];let mut leaf=t.clone();for &i in &path{leaf=leaf.children[i].clone()}
        let original=leaf.clone();leaf.local.delta[0]+=2;
        let next=b.replace(id,&path,Some(leaf)).unwrap();
        assert!(b.allocated()-old<=path.len()+1);
        assert_eq!(b.record_on_path(id,&[1]).unwrap(),b.record_on_path(next,&[1]).unwrap());
        assert_eq!(b.record_on_path(id,&[0,1]).unwrap(),b.record_on_path(next,&[0,1]).unwrap());
        assert_eq!(b.replace(next,&path,Some(original)).unwrap(),id);
    }
    #[test]fn invalid_candidate_rolls_back(){
        let t=symmetric(3);let mut b=Bank::default();let id=b.encode(&t).unwrap();let old=b.allocated();
        let mut leaf=t.children[0].clone();leaf.local.delta[1]=-1;
        assert!(b.replace(id,&[0],Some(leaf)).is_err());assert_eq!(b.allocated(),old);
        assert_eq!(b.decode(id).unwrap(),t);
    }
    #[test]fn rejects_oversized(){let mut t=symmetric(1);t.children[0].local.delta[0]=i64::MIN;assert!(direct(&t).is_err());}
}

pub mod growth;

pub mod species;
