use std::{fs,env};
fn dot(a:&[i64],b:&[i64])->i64{a.iter().zip(b).map(|(x,y)|x*y).sum()}
fn ds(a:&[i64],b:&[i64])->i64{a.iter().zip(b).map(|(x,y)|(x-y)*(x-y)).sum()}
fn main(){
let s=fs::read_to_string(env::args().nth(1).unwrap()).unwrap();
let ncases:usize=env::args().nth(2).unwrap().parse().unwrap();let mut pts=vec![Vec::<Vec<i64>>::new();ncases];let mut rows=pts.clone();let mut samples=vec![Vec::<i64>::new();ncases];
for l in s.lines(){let mut a=l.split_whitespace();let t=a.next().unwrap();let n:Vec<i64>=a.map(|x|x.parse().unwrap()).collect();let j=n[0]as usize;match t{"P"=>pts[j].push(n),"R"=>rows[j].push(n),"S"=>samples[j]=n,_=>panic!()}}
let mut count=0;
for j in 0..ncases {
 let mut scores=Vec::new();let mut valid=Vec::new();
 for r in &rows[j]{
  let v=&r[2..5];let n=&r[5..8];let g=&r[8..11];let pressure=(1..=4).map(|a|{let p:Vec<_>=v.iter().map(|x|x*a/4).collect();pts[j].iter().filter(|x|ds(&p,&x[1..])<=2500).count()as i64}).sum::<i64>();
  assert_eq!(pressure,r[15]);let score=dot(v,&[12,-7,40]).div_euclid(60)-3*pressure-r[14]*ds(v,g)/320;assert_eq!(score,r[16]);
  scores.push(score);valid.push(dot(v,n)>0&&v[2]>0&&((r[11]==0&&r[12]==0&&r[13]==0)||dot(v,&r[11..14])>0));count+=1;
 }
 let best=*scores.iter().zip(&valid).filter_map(|(s,e)|if *e{Some(s)}else{None}).max().unwrap();let weights:Vec<u64>=scores.iter().zip(&valid).map(|(s,e)|if *e{(1+(210+s-best).max(0).pow(2))as u64}else{0}).collect();
 for (r,w) in rows[j].iter().zip(&weights){assert_eq!(r[17]as u64,*w)}
 let s=&samples[j];let mut seed=s[1] as u64;let sum=weights.iter().sum::<u64>();let lim=(1u128<<64)-(1u128<<64)%sum as u128;
 let ticket=loop{seed=seed.wrapping_add(0x9E3779B97F4A7C15);let mut z=seed;z=(z^(z>>30)).wrapping_mul(0xBF58476D1CE4E5B9);z=(z^(z>>27)).wrapping_mul(0x94D049BB133111EB);z^=z>>31;if (z as u128)<lim{break z%sum}};
 assert_eq!(ticket,s[3]as u64);let mut c=0;let idx=weights.iter().position(|w|{c+=w;ticket<c}).unwrap();assert_eq!(idx,s[2]as usize);
}
println!("PASS independent Rust: {} direction candidates, {} categorical draws",count,ncases)
}
