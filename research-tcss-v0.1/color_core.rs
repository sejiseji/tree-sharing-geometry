use std::{fs,time::Instant,hint::black_box};
type K=[u8;4]; type RGB=[u8;4];
const LEAF:[[u8;3];10]=[[0x24,0x54,0x53],[0x23,0x60,0x53],[0x2f,0x6e,0x52],[0x3f,0x81,0x50],[0x51,0x95,0x4c],[0x70,0xa4,0x41],[0x89,0xb4,0x45],[0xaa,0xbd,0x48],[0xbe,0xcc,0x61],[0xc9,0xd4,0x5a]];
const BARK:[[u8;3];5]=[[0x67,0x43,0x35],[0x73,0x4d,0x39],[0x7e,0x58,0x43],[0x60,0x3c,0x32],[0x88,0x5d,0x43]];
const AUTUMN:[[u8;3];10]=[[0x72,0x59,0x3a],[0x8b,0x50,0x32],[0xa8,0x5a,0x35],[0xb9,0x6b,0x37],[0xc2,0x7a,0x39],[0xd2,0x99,0x3f],[0xe7,0xab,0x43],[0xdf,0xa3,0x4f],[0xf1,0xc3,0x5b],[0xf5,0xcf,0x69]];
#[derive(Clone,Copy,PartialEq,Eq)]struct State{season:u8,day:u8,private:[i16;3],shade:[u8;32]}
fn tint(k:K,s:&State)->RGB {
 let leaf=k[0]==1;let p=k[1]as usize;let t=k[2]as usize;let w=k[3]as usize;
 let base=if leaf{LEAF[p]}else{BARK[p]};
 let e=if leaf{(s.season as i32+(s.season as i32*s.private[t] as i32)/255).clamp(0,255)}else{0};
 let dst=if leaf{AUTUMN[p]}else{base};
 let delta:[i32;3]=match s.day {1=>[12,3,-14],2=>[-14,-7,15],_=>[0,0,0]};
 let mut out=[0,0,0,255];
 for j in 0..3 { let v=((base[j] as i32*(255-e)+dst[j] as i32*e+127)/255+delta[j]).clamp(0,255);
  out[j]=((v*(255-s.shade[w] as i32)+127)/255)as u8}
 out
}
fn dirty(k:K,a:&State,b:&State)->bool{
 a.day!=b.day || a.shade[k[3]as usize]!=b.shade[k[3]as usize] ||
 (k[0]==1 && (a.season!=b.season || a.private[k[2]as usize]!=b.private[k[2]as usize]))
}
fn base()->State{State{season:0,day:0,private:[70,-55,12],shade:[0;32]}}
fn direct(keys:&[K],s:&State)->Vec<RGB>{keys.iter().map(|&k|tint(k,s)).collect()}
fn palette(keys:&[K],s:&State)->Vec<RGB>{direct(keys,s)}
fn expand(p:&[RGB],ids:&[usize])->Vec<RGB>{ids.iter().map(|&i|p[i]).collect()}
fn patch(keys:&[K],old:&State,new:&State,p:&mut [RGB])->usize{
 let mut n=0; for (i,&k) in keys.iter().enumerate(){if dirty(k,old,new){p[i]=tint(k,new);n+=1}} n
}
fn write(path:&str,v:&[RGB]){let bytes:Vec<u8>=v.iter().flatten().copied().collect();fs::write(path,bytes).unwrap()}
fn loadkeys(path:&str)->Vec<K>{fs::read(path).unwrap().chunks_exact(4).map(|a|a.try_into().unwrap()).collect()}
fn med(mut v:Vec<f64>)->f64{v.sort_by(|a,b|a.partial_cmp(b).unwrap());v[v.len()/2]}
fn main(){
 let keys=loadkeys("results/keys.bin");let points=loadkeys("results/facekeys.bin");
 let ids:Vec<usize>=fs::read("results/faceclasses.bin").unwrap().chunks_exact(2).map(|a|u16::from_le_bytes(a.try_into().unwrap())as usize).collect();
 assert_eq!(points.len(),ids.len());for (p,&i) in points.iter().zip(&ids){assert_eq!(*p,keys[i]);}
 let a=base();let mut b=a;b.season=125;let mut c=b;c.season=245;let mut d=b;d.day=1;
 // Find a populated shared light cell; select maximal support containing multiple individuals' leaves if present.
 let mut sets=[0u8;32];for k in &points{if k[0]==1{sets[k[3]as usize]|=1<<k[2];}}
 let mut counts=[0usize;32];for k in &points{counts[k[3]as usize]+=1;}
 let w=(0..32).max_by_key(|&i|(sets[i].count_ones(),counts[i])).unwrap();
 let mut local=b;local.shade[w]=65;
 let mut individual=b;individual.private[1]=55;
 let scenarios=vec![("summer",a),("early",b),("late",c),("golden",d),("shade",local),("individual",individual)];
 let p0=direct(&keys,&b);
 for (name,s) in &scenarios{
  let p=palette(&keys,s);let raw=direct(&points,s);assert_eq!(raw,expand(&p,&ids));
  write(&format!("game/{name}.rgba"),&p);write(&format!("results/{name}-direct.rgba"),&raw);
  let mut updated=p0.clone();let n=patch(&keys,&b,s,&mut updated);assert_eq!(updated,p);
  let touched=points.iter().filter(|&&k|dirty(k,&b,s)).count();
  let changed=direct(&points,&b).iter().zip(&raw).filter(|(x,y)|x!=y).count();
  println!("{name}: dirty keys {n}, touched faces {touched}, changed faces {changed}, exact");
 }
 // Random state variables, independent direct point evaluation and exact grouped expansion.
 let mut rng=1234567u64;fn next(r:&mut u64)->u8{*r=r.wrapping_mul(6364136223846793005).wrapping_add(1);(*r>>56)as u8}
 let mut prev=a; let mut cache=palette(&keys,&a);
 for _ in 0..128{let mut s=prev;s.season=next(&mut rng);s.day=next(&mut rng)%3;
 for x in &mut s.private{*x=next(&mut rng)as i16-128}for x in &mut s.shade{*x=next(&mut rng)%90}
 assert_eq!(direct(&points,&s),expand(&palette(&keys,&s),&ids));patch(&keys,&prev,&s,&mut cache);assert_eq!(cache,palette(&keys,&s));prev=s;}
 println!("scenarios=134, face-state comparisons={}",134*points.len());
 println!("faces={} keys={} target_region={} region_faces={} tree_leaf_mask={:03b}",points.len(),keys.len(),w,counts[w],sets[w]);
 // Alternative states share current color; exchanging profiles fails later.
 let k0=[1,4,0,0];let k1=[1,4,1,0];assert_eq!(tint(k0,&a),tint(k1,&a));assert_ne!(tint(k0,&b),tint(k1,&b));
 // Timings: direct CPU material updates vs only grouped palette, and grouped expansion separately.
 let(mut t0,mut t1,mut t2,mut t3)=(vec![],vec![],vec![],vec![]);
 for i in 0..80{let mut s=b;s.season=40+(i%190)as u8;
 let mut trial=|which:u8|{let start=Instant::now(); match which{
 0=>{black_box(direct(&points,&s));t0.push(start.elapsed().as_secs_f64()*1000.)},
 1=>{black_box(palette(&keys,&s));t1.push(start.elapsed().as_secs_f64()*1000.)},
 2=>{black_box(expand(&palette(&keys,&s),&ids));t2.push(start.elapsed().as_secs_f64()*1000.)},
 _=>{let mut x=p0.clone();black_box(patch(&keys,&b,&local,&mut x));t3.push(start.elapsed().as_secs_f64()*1000.)}
 }};if i%2==0{for j in 0..4{trial(j)}}else{for j in (0..4).rev(){trial(j)}}
 }
 println!("median_ms direct_faces={:.6} palette_only={:.6} grouped_expand={:.6} local_patch={:.6}",med(t0),med(t1),med(t2),med(t3));
 fs::write("results/state.txt",format!("patch={}\nkeys={}\nfaces={}\n",w,keys.len(),points.len())).unwrap();
}
#[cfg(test)]mod tests{use super::*; #[test]fn reference(){let s=base();assert_eq!(tint([1,0,0,0],&s),[36,84,83,255]);assert_eq!(tint([0,0,0,0],&s),[103,67,53,255]);}
 #[test]fn support(){let a=base();let mut b=a;b.season=100;assert!(!dirty([0,2,0,0],&a,&b));assert!(dirty([1,3,0,0],&a,&b));b=a;b.shade[3]=80;assert!(!dirty([1,3,0,2],&a,&b));assert!(dirty([1,3,0,3],&a,&b));}
 #[test]fn counterexample(){let a=base();let mut b=a;b.season=180;assert_eq!(tint([1,4,0,0],&a),tint([1,4,1,0],&a));assert_ne!(tint([1,4,0,0],&b),tint([1,4,1,0],&b));}
 #[test]fn patch_identity(){let a=base();let mut d=a;d.shade[5]=75;let ks=[[0,0,0,5],[1,0,0,4],[1,7,2,5]];let mut p=palette(&ks,&a);assert_eq!(patch(&ks,&a,&d,&mut p),2);assert_eq!(p,palette(&ks,&d));}}
