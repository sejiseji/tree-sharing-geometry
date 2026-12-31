from group_orbit import *
v=decode((SOURCE/"leaf.tsgo").read_bytes())[0]
for mm in (2,4):
 out,rec,m=approx_leaves(v,mm/1000,write=f"leaf_group_proxy_{mm}mm.bin")
 (OUT/f"leaf_proxy_{mm}mm.f32").write_bytes(b"".join(struct.pack("<3f",*p) for p in out))
 print(mm,m,flush=True)
