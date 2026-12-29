use std::io::{self,Write};
use std::path::Path;
const MAGIC:&[u8]=b"TSGO02";
#[derive(Clone)]
struct Temp{n:u32,faces:Vec<Vec<u32>>}
struct Cursor<'a>{buf:&'a[u8],p:usize}
impl<'a> Cursor<'a>{
    fn take(&mut self,n:usize)->Result<&'a[u8],&'static str>{
        let end=self.p.checked_add(n).ok_or("overflow")?;
        let b=self.buf.get(self.p..end).ok_or("truncated")?;self.p=end;Ok(b)
    }
    fn u8(&mut self)->Result<u8,&'static str>{Ok(self.take(1)?[0])}
    fn u16(&mut self)->Result<u16,&'static str>{Ok(u16::from_le_bytes(self.take(2)?.try_into().unwrap()))}
    fn u32(&mut self)->Result<u32,&'static str>{Ok(u32::from_le_bytes(self.take(4)?.try_into().unwrap()))}
}
fn decode(data:&[u8])->Result<Vec<u8>,&'static str>{
    if data.len()>100_000_000{return Err("file budget")}
    let mut c=Cursor{buf:data,p:0};
    if c.take(6)?!=MAGIC{return Err("magic")}
    let (nt,nb,nv,nf)=(c.u32()? as usize,c.u32()? as usize,c.u32()?,c.u32()?);
    let color=c.u8()?;
    if color>1||nt==0||nt>65535||nb==0||nb>1_000_000||nv>2_000_000||nf>2_000_000{return Err("bounds")}
    let mut templates=vec![];let mut unique_faces=0usize;
    for _ in 0..nt{
        let n=c.u32()?;let f=c.u32()? as usize;
        if n<3||n>nv||f==0||f>nf as usize{return Err("template bounds")}
        unique_faces+=f;if unique_faces>nf as usize{return Err("template budget")}
        let mut faces=vec![];
        for _ in 0..f{
            let k=c.u8()? as usize;if k<3{return Err("arity")}
            let mut face=vec![];
            for _ in 0..k{let index=c.u32()?;if index>=n{return Err("index")}face.push(index);}
            faces.push(face);
        }
        templates.push(Temp{n,faces});
    }
    let mut ids=vec![];let mut used=vec![false;nt];
    let(mut v,mut f,mut corners)=(0u32,0u32,0usize);
    // Validate cumulative bounds before allocating output arrays.
    for _ in 0..nb{
        let id=c.u16()? as usize;let t=templates.get(id).ok_or("reference")?;
        used[id]=true;
        v=v.checked_add(t.n).ok_or("vertices")?;f=f.checked_add(t.faces.len() as u32).ok_or("faces")?;
        if v>nv||f>nf{return Err("coverage")}
        for face in &t.faces{corners=corners.checked_add(face.len()).ok_or("corners")?}
        if corners>8_000_000{return Err("corner budget")}
        ids.push(id)
    }
    if v!=nv||f!=nf||used.contains(&false){return Err("coverage")}
    let pos=c.take(12*nv as usize)?;
    let attrs=c.take(2*nf as usize)?;
    if attrs.chunks_exact(2).any(|a|a[1]>1){return Err("smooth")}
    let rgba=if color==1{c.take(16*corners)?}else{&[]};
    if c.p!=data.len(){return Err("trailing")}
    let bytes=pos.len()+4*(nf as usize+corners)+attrs.len()+rgba.len();
    let mut out=Vec::with_capacity(bytes);out.extend_from_slice(pos);
    let mut base=0u32;
    for id in ids{
        let t=&templates[id];
        for face in &t.faces{
            out.extend((face.len() as u32).to_le_bytes());
            for idx in face{out.extend((base+idx).to_le_bytes());}
        }
        base+=t.n;
    }
    out.extend_from_slice(attrs);out.extend_from_slice(rgba);
    assert_eq!(out.len(),bytes);Ok(out)
}
fn main()->Result<(),Box<dyn std::error::Error>>{
    let args:Vec<_>=std::env::args_os().collect();
    if args.len()!=3{return Err("usage: tsg-octs-check input.tsgo canonical.bin".into())}
    let bytes=std::fs::read(&args[1])?;
    let canonical=decode(&bytes).map_err(|e|io::Error::new(io::ErrorKind::InvalidData,e))?;
    let target=Path::new(&args[2]);
    let mut file=std::fs::OpenOptions::new().create_new(true).write(true).open(target)?;
    file.write_all(&canonical)?;
    println!("PASS {} canonical bytes",canonical.len());Ok(())
}
#[cfg(test)]mod tests{
 use super::*;
 fn fixture()->Vec<u8>{
    let mut v=MAGIC.to_vec();
    for n in [1u32,2,6,2]{v.extend(n.to_le_bytes())}v.push(0);
    for n in [3u32,1]{v.extend(n.to_le_bytes())}v.push(3);
    for n in [0u32,1,2]{v.extend(n.to_le_bytes())}
    v.extend([0,0,0,0]);v.extend([0;72]);v.extend([0,0,1,1]);v
 }
 #[test]fn exact(){let v=fixture();let b=decode(&v).unwrap();assert_eq!(b.len(),108);assert_eq!(&b[88..104],&[3,0,0,0,3,0,0,0,4,0,0,0,5,0,0,0]);}
 #[test]fn all_truncations(){let v=fixture();for i in 0..v.len(){assert!(decode(&v[..i]).is_err())}}
 #[test]fn trailing(){let mut v=fixture();v.push(0);assert!(decode(&v).is_err())}
 #[test]fn unknown_ref(){let mut v=fixture();v[44]=9;assert!(decode(&v).is_err())}
 #[test]fn invalid_local_index(){let mut v=fixture();v[40]=9;assert!(decode(&v).is_err())}
}
