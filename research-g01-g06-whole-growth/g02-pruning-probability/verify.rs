use std::fs;
fn rows(p:&str)->Vec<Vec<i64>>{fs::read_to_string(p).unwrap().lines().map(|l|l.split('\t').map(|v|v.parse().unwrap()).collect()).collect()}
type V=[i64;3];
fn dot(a:V,b:V)->i64{(0..3).map(|i|a[i]*b[i]).sum()}
fn d2(a:V,b:V)->i64{(0..3).map(|i|(a[i]-b[i]).pow(2)).sum()}
fn next(s:&mut u64)->u64{*s=s.wrapping_add(0x9E3779B97F4A7C15);let mut z=*s;z=(z^(z>>30)).wrapping_mul(0xBF58476D1CE4E5B9);z=(z^(z>>27)).wrapping_mul(0x94D049BB133111EB);z^(z>>31)}
fn sample(w:&[i64],seed:i64)->(i64,i64){
 let n=w.iter().sum::<i64>() as u128;if n==0{return(-1,-1);}
 let lim=(1u128<<64)-(1u128<<64)%n;let mut s=seed as u64;
 let t=loop{let u=next(&mut s)as u128;if u<lim{break (u%n)as i64;}};
 let mut c=0;for (i,x)in w.iter().enumerate(){c+=x;if t<c{return(i as i64,t);}}panic!("no interval")
}
fn main(){
 let mut pointsets=vec![Vec::<V>::new();9];for r in rows("results/points.tsv"){pointsets[r[0]as usize].push(r[1..4].try_into().unwrap());}
 let data=rows("results/scores.tsv");let mut weights=vec![Vec::new();36];let mut nc=0;let mut npressure=0;
 for batch in data.chunks_exact(48){
  let mut sc=Vec::new();let j=batch[0][0]as usize;
  for r in batch{
   let v:V=r[2..5].try_into().unwrap();let l:V=r[5..8].try_into().unwrap();let t:V=r[8..11].try_into().unwrap();
   let p:i64=(1..=4).map(|k|{let a=v.map(|x|x*k/4);pointsets[j/4].iter().filter(|x|d2(a,**x)<=2500).count()as i64}).sum();
   assert_eq!(p,r[13]);npressure+=pointsets[j/4].len()*4;
   let s=dot(v,l).div_euclid(60)-3*p-(r[11]*d2(v,t)).div_euclid(320);assert_eq!(s,r[14]);sc.push(s);nc+=1;
  }
  let best=*sc.iter().max().unwrap();
  for (i,r) in batch.iter().enumerate(){let w=if r[12]==1{1+(210+sc[i]-best).max(0).pow(2)}else{0};assert_eq!(w,r[15]);weights[j].push(w);}
 }
 let mut nd=0;for r in rows("results/samples.tsv"){assert_eq!(sample(&weights[r[0]as usize],r[1]),(r[2],r[3]));nd+=1;}
 let mut nl=0;for case in rows("results/ledger.tsv").chunks_exact(48){
  let mut stage=[0i64;3];let mut water=0;let mut carbon=0;
  for r in case {
   let [k,tick,i,iw,ic,old,new,w,c,g]:[i64;10]=r.as_slice().try_into().unwrap();let i=i as usize;
   water+=iw;carbon+=ic;assert_eq!(stage[i],old);
   let can=k!=3&&old<8&&water>=1&&carbon>=2;assert_eq!(g,can as i64);
   if can{water-=1;carbon-=2;stage[i]+=1;}
   assert_eq!((stage[i],water,carbon),(new,w,c));assert!(water>=0&&carbon>=0);if k==1&&tick<4{assert_eq!(g,0);}
   if k==4&&tick==7&&i==((tick+2)%3)as usize{assert_eq!(stage,[8,8,8]);}
   nl+=1;
  }
 }
 println!("Independent Rust PASS: {nc} scores, {npressure} brute force point-distance evaluations, {nd} categorical draws and {nl} resource ledgers (including EASY).");
}
