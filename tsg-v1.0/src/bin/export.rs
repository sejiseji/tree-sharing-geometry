use tsg::*;
use tsg::species::specimen;
use tsg::growth::{step,Env};
use std::fmt::Write;
fn path_string(path:&[usize])->String{path.iter().map(|i|i.to_string()).collect::<Vec<_>>().join("/")}
fn trees(t:&Tree,path:&mut Vec<usize>,local:&mut String){
 let l=&t.local;let side=match l.side{Side::Collar=>"collar",Side::Crown=>"crown",Side::Root=>"root"};
 writeln!(local,"{},{},{},{},{},{},{},{},{}",path_string(path),side,l.delta[0],l.delta[1],l.delta[2],l.yaw,l.radius,l.age,t.children.len()).unwrap();
 for (i,c) in t.children.iter().enumerate(){path.push(i);trees(c,path,local);path.pop();}
}
fn output(name:&str,t:&Tree,b:&mut Bank,id:usize)->Result<(),Box<dyn std::error::Error>>{
 let a=direct(t)?;let sections=b.sections(id)?;
 assert_eq!(a,sections);assert_eq!(b.decode(id)?,*t);
 let mut csv=String::from("path,side,sx,sy,sz,ex,ey,ez,radius,terminal\n");
 for s in &sections {if s.side==Side::Collar{continue}let path=path_string(&s.path);let side=if s.side==Side::Root{"root"}else{"crown"};
    writeln!(csv,"{path},{side},{},{},{},{},{},{},{},{}",s.start[0],s.start[1],s.start[2],s.end[0],s.end[1],s.end[2],s.radius,u8::from(s.terminal))?;
 }
 let mut local=String::from("path,side,dx,dy,dz,yaw,radius,age,children\n");
 trees(t,&mut vec![],&mut local);
 std::fs::write(format!("game/generated/{name}.csv"),csv)?;
 std::fs::write(format!("game/generated/{name}.local"),local)?;
 println!("{name}: {} occurrence sections incl collar; {} reachable records",a.len(),b.reachable(id)?);
 Ok(())
}
fn main()->Result<(),Box<dyn std::error::Error>>{
 for n in ["cherry","pine","willow"]{
   let t=specimen(n)?;let mut bank=Bank::default();let id=bank.encode(&t)?;
   output(n,&t,&mut bank,id)?;
   let mut grown=t.clone();
   let mut ledger=String::from("step,offered,used,unused,requests,unique_rules\n");
   for i in 0..2{let e=Env{wet_left:8,wet_right:5,light_left:4,light_right:8};
      let a=step(&grown,e,false)?;let b=step(&grown,e,true)?;assert_eq!(a.tree,b.tree);assert_eq!(a.ledger,b.ledger);
      writeln!(ledger,"{i},{},{},{},{},{}",b.ledger.offered,b.ledger.used,b.ledger.unused,b.requests,b.evaluations)?;
      grown=b.tree;
   }
   std::fs::write(format!("game/generated/{n}-growth.ledger"),ledger)?;
   let grown_id=bank.encode(&grown)?;output(&format!("{n}-grown"),&grown,&mut bank,grown_id)?;
   // One crown limb (first near the top of the trunk) and one root lateral.
   let target=match n{"cherry"=>vec![0,0,0],"pine"=>vec![0,0],"willow"=>vec![0,0,0],_=>unreachable!()};
   let cut=bank.replace(id,&target,None)?;
   let root_cut=bank.replace(cut,&[1,0],None)?;
   let pruned=bank.decode(root_cut)?;
   assert!(direct(&pruned)?.len()<direct(&t)?.len());
   assert_eq!(bank.decode(id)?,t);
   output(&format!("{n}-pruned"),&pruned,&mut bank,root_cut)?;
 }
 Ok(())
}
