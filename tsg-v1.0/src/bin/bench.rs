use std::time::Instant;
use std::hint::black_box;
use tsg::*;
use tsg::growth::*;
fn median(mut v:Vec<u128>)->u128{v.sort_unstable();v[v.len()/2]}
fn main(){
 println!("depth\tnodes\trecords\tdirect_decode_us\tshared_decode_us\tencode_us\tstep_direct_us\tstep_shared_us\trules_direct\trules_shared");
 for d in [3,6,9,11]{
    let t=symmetric(d);let mut b=Bank::default();let id=b.encode(&t).unwrap();
    let s=direct(&t).unwrap();assert_eq!(s,b.sections(id).unwrap());
    let e=Env{wet_left:8,wet_right:5,light_left:4,light_right:8};
    let a=step(&t,e,false).unwrap();let c=step(&t,e,true).unwrap();assert_eq!(a.tree,c.tree);
    let mut dd=vec![];let mut sd=vec![];let mut en=vec![];let mut gd=vec![];let mut gs=vec![];
    for i in 0..21{
      let now=Instant::now();black_box(direct(black_box(&t)).unwrap());let x=now.elapsed().as_micros();
      let now=Instant::now();black_box(b.sections(black_box(id)).unwrap());let y=now.elapsed().as_micros();
      let now=Instant::now();let mut b2=Bank::default();black_box(b2.encode(black_box(&t)).unwrap());let z=now.elapsed().as_micros();
      // Alternate order between iterations to reduce warm-cache bias for growth comparison.
      let (p,q)=if i%2==0{let now=Instant::now();black_box(step(&t,e,false).unwrap());let p=now.elapsed().as_micros();
         let now=Instant::now();black_box(step(&t,e,true).unwrap());(p,now.elapsed().as_micros())}
      else{let now=Instant::now();black_box(step(&t,e,true).unwrap());let q=now.elapsed().as_micros();
         let now=Instant::now();black_box(step(&t,e,false).unwrap());(now.elapsed().as_micros(),q)};
      if i>0{dd.push(x);sd.push(y);en.push(z);gd.push(p);gs.push(q);}
    }
    println!("{d}\t{}\t{}\t{}\t{}\t{}\t{}\t{}\t{}\t{}",s.len(),b.reachable(id).unwrap(),median(dd),median(sd),median(en),median(gd),median(gs),a.evaluations,c.evaluations);
 }
}
