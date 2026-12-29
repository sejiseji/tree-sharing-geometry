//! Three hand-authored *parameter profiles*, not species-calibrated botany.
use crate::*;
fn crown(d:V,y:u8,r:u32,c:Vec<Tree>)->Tree{node(Side::Crown,d,y,r,c)}
fn root(d:V,y:u8,r:u32,c:Vec<Tree>)->Tree{node(Side::Root,d,y,r,c)}
fn roots(style:u8)->Vec<Tree>{
    let count=if style==2{8}else{6};
    let mut out=Vec::new();
    for i in 0..count{
      let q=(i%4) as u8;
      let width=if style==2{14}else{9+((i*3)%5) as i64};
      let z=if i<4{0}else{width/2};
      let depth=if style==1{5}else{3};
      let tip=|yaw|root([5,-2,1],yaw,1,vec![]);
      let sub=|yaw|root([width/2,-depth,2],yaw,2,vec![tip(0),tip(1)]);
      out.push(root([width,-depth,z],q,4,vec![sub(0),sub(3)]));
    }
    if style==1{out.push(root([0,-12,1],0,5,vec![root([2,-6,0],0,2,vec![])]));}
    out
}
fn cherry_twig(h:u8,yaw:u8,variant:i64)->Tree {
  let l=4+2*i64::from(h);
  let kids=if h==0{vec![]}else{vec![cherry_twig(h-1,0,1),cherry_twig(h-1,1,-1),cherry_twig(h-1,3,0)]};
  crown([l,4+i64::from(h),variant*2],yaw,u32::from(h)+1,kids)
}
fn cherry()->Tree{
 let mut forks=vec![];
 for i in 0..4 {
   forks.push(crown([9,8,if i%2==0{3}else{-3}],i,5,vec![cherry_twig(2,0,0),cherry_twig(1,1,1),cherry_twig(1,3,-1)]));
 }
 let trunk=crown([1,13,0],0,11,vec![crown([-1,10,1],0,8,forks),crown([8,6,4],1,5,vec![cherry_twig(2,0,0),cherry_twig(1,1,0)])]);
 let mut children=vec![trunk];children.extend(roots(0));node(Side::Collar,[0;3],0,14,children)
}
fn pine_twig(h:u8,yaw:u8,scale:i64)->Tree{
  let l=scale+2*i64::from(h);
  crown([l,1+i64::from(h),1],yaw,u32::from(h)+1,
        if h==0{vec![]}else{vec![pine_twig(h-1,0,scale),pine_twig(h-1,1,scale),pine_twig(h-1,3,scale)]})
}
fn pine_tier(level:u8)->Tree{
  let r=10-u32::from(level);let length=12-2*i64::from(level);
  let mut children=vec![];
  for q in 0..4{
    children.push(crown([length+if q==1{2}else{0},1,if q%2==0{2}else{-2}],q,5-u32::from(level.min(3)),
       vec![pine_twig(1,0,2),pine_twig(1,1,2),pine_twig(1,3,2)]));
  }
  if level<3{children.push(pine_tier(level+1));}else{children.push(crown([1,6,0],0,2,vec![pine_twig(0,0,2),pine_twig(0,1,2)]));}
  crown([if level%2==0{1}else{-1},if level==0{12}else{8},1],0,r,children)
}
fn pine()->Tree{ let mut c=vec![pine_tier(0)];c.extend(roots(1));node(Side::Collar,[0;3],0,14,c)}
fn drape(yaw:u8,side:i64,length:i64)->Tree{
  // Downward tips remain above collar in all supplied profiles.
  crown([4,3,side],yaw,2,vec![
      crown([3,-3,side],0,1,vec![crown([1,-length,1],0,1,vec![crown([0,-8,0],0,1,vec![])])]),
      crown([2,-4,-side],1,1,vec![crown([0,-length,0],0,1,vec![crown([1,-7,0],0,1,vec![])])])
  ])
}
fn willow()->Tree{
 let mut forks=vec![];
 for q in 0..4 {
   forks.push(crown([10,8,if q%2==0{3}else{-3}],q,5,vec![
      drape(0,1,13),drape(1,-1,12),drape(3,1,14),
      crown([5,2,-2],0,3,vec![drape(0,-1,13),drape(1,1,15),drape(3,1,12)])]));
 }
 let trunk=crown([1,17,-1],0,12,vec![crown([-2,13,1],0,8,forks)]);
 let mut children=vec![trunk];children.extend(roots(2));node(Side::Collar,[0;3],0,14,children)
}
pub fn specimen(name:&str)->Result<Tree,&'static str>{
 let t=match name{"cherry"=>cherry(),"pine"=>pine(),"willow"=>willow(),_=>return Err("unknown specimen")};
 direct(&t)?;Ok(t)
}
#[cfg(test)] mod tests{
 use super::*;
 #[test]fn all_specimens_exact(){for name in ["cherry","pine","willow"]{
   let t=specimen(name).unwrap();let s=direct(&t).unwrap();
   let mut b=Bank::default();let id=b.encode(&t).unwrap();assert_eq!(b.sections(id).unwrap(),s);
   assert_eq!(b.decode(id).unwrap(),t);
   assert!(s.iter().any(|x|x.side==Side::Root&&x.end[1]<0));assert!(s.iter().any(|x|x.side==Side::Crown&&x.end[1]>0));
 }}
 #[test]fn profile_difference(){let a=specimen("cherry").unwrap();let b=specimen("pine").unwrap();let c=specimen("willow").unwrap();assert_ne!(a,b);assert_ne!(a,c);assert_ne!(b,c);}
 #[test]fn unknown_profile_refused(){assert!(specimen("other").is_err());}
}
