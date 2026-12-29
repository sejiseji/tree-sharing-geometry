use tsg::*;
use tsg::growth::*;
fn main(){
  println!("depth\tsections\treachable_representatives\tmatching");
  for d in 0..=12 { let t=symmetric(d);let mut b=Bank::default();let id=b.encode(&t).unwrap();
    let direct=direct(&t).unwrap();let decoded=b.sections(id).unwrap();
    assert_eq!(direct,decoded);println!("{d}\t{}\t{}\ttrue",direct.len(),b.reachable(id).unwrap());
  }
  let mut t=symmetric(5);
  println!("step\trequests\tunique_rules\toffered\tused\tunused\tsections");
  for i in 0..=5 {let e=Env{wet_left:8-i,wet_right:4+i/2,light_left:8,light_right:i};
    let a=step(&t,e,false).unwrap();let b=step(&t,e,true).unwrap();assert_eq!(a.tree,b.tree);assert_eq!(a.ledger,b.ledger);
    println!("{i}\t{}\t{}\t{}\t{}\t{}\t{}",b.requests,b.evaluations,b.ledger.offered,b.ledger.used,b.ledger.unused,direct(&b.tree).unwrap().len());
    t=b.tree;
  }
}
