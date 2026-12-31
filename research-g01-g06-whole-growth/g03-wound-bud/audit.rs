use std::{fs,env};
fn dot(a:&[i64],b:&[i64])->i64{a.iter().zip(b).map(|(x,y)|x*y).sum()}
fn ds(a:&[i64],b:&[i64])->i64{a.iter().zip(b).map(|(x,y)|(x-y)*(x-y)).sum()}
fn main(){
let input=fs::read_to_string(env::args().nth(1).unwrap()).unwrap();
let mut pts=vec![Vec::<Vec<i64>>::new();12];let mut rows=vec![Vec::<Vec<i64>>::new();12];let mut samp=vec![Vec::<Vec<i64>>::new();12];
for l in input.lines(){let mut a=l.split_whitespace();let typ=a.next().unwrap();let n:Vec<i64>=a.map(|x|x.parse().unwrap()).collect();let j=n[0] as usize;match typ{"P"=>pts[j].push(n),"R"=>rows[j].push(n),"S"=>samp[j].push(n),_=>panic!()}}
let(mut count,mut draws)=(0,0);
for j in 0..12 {let mut sc=Vec::new();let mut elig=Vec::new();
for r in &rows[j] {let p=&r[3..6];let n=&r[6..9];let w=&r[9..12];let v=&r[12..15];let g=&r[15..18];
let e=r[19]==1&&ds(p,w)>=144&&dot(n,v)>0;assert_eq!(e,r[20]==1);
let pressure=(1..=4).map(|i|{let a:Vec<_>=(0..3).map(|k|p[k]+v[k]*i/4).collect();pts[j].iter().filter(|x|ds(&a,&x[1..])<=2500).count() as i64}).sum::<i64>();
assert_eq!(pressure,r[21]);let endpoint:Vec<_>=(0..3).map(|k|p[k]+v[k]).collect();let score=dot(v,&[12,-7,40]).div_euclid(60)-3*pressure-r[18]*ds(&endpoint,g)/320;
assert_eq!(score,r[22]);sc.push(score);elig.push(e);count+=1;}
let best=*sc.iter().zip(&elig).filter_map(|(s,e)|if *e{Some(s)}else{None}).max().unwrap();let weights:Vec<u64>=sc.iter().zip(&elig).map(|(s,e)|if *e{(1+(210+s-best).max(0).pow(2)) as u64}else{0}).collect();
for (r,w) in rows[j].iter().zip(&weights){assert_eq!(r[23] as u64,*w);}
for r in &samp[j]{let mut seed=r[1] as u64;let total=weights.iter().sum::<u64>();let limit=(1u128<<64)-(1u128<<64)%total as u128;let ticket=loop{seed=seed.wrapping_add(0x9E3779B97F4A7C15);let mut z=seed;z=(z^(z>>30)).wrapping_mul(0xBF58476D1CE4E5B9);z=(z^(z>>27)).wrapping_mul(0x94D049BB133111EB);z^=z>>31;if (z as u128)<limit{break z%total}};assert_eq!(ticket,r[3] as u64);let mut c=0;let idx=weights.iter().position(|w|{c+=w;ticket<c}).unwrap();assert_eq!(idx,r[2] as usize);draws+=1;}
}
println!("PASS independent exhaustive Rust oracle: {} candidates, {} draws",count,draws);
}
