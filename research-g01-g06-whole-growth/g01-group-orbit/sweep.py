from group_orbit import *
import zlib
v=decode((SOURCE/"leaf.tsgo").read_bytes())[0]
raw=b"".join(struct.pack("<3f",*p) for p in v)
result=[]
for mm in (.25,.5,1.,2.,4.):
    _,_,m=approx_leaves(v,mm/1000,write=False)
    m["tolerance_mm"]=mm
    m["position_reduction_percent"]=100*(1-m["position_bytes_proxy_encoded"]/m["position_bytes_direct"])
    m["prefer_direct"]=m["position_bytes_proxy_encoded"]>=m["position_bytes_direct"]
    result.append(m);print(mm,m["accepted"],m["cross_tree"],round(m["position_reduction_percent"],3),flush=True)
proxy=(OUT/"leaf_group_proxy.bin").read_bytes()
(OUT/"tradeoff.json").write_text(json.dumps({"sweep":result,"raw_zlib":len(zlib.compress(raw,9)),"proxy_zlib":len(zlib.compress(proxy,9))},indent=2))
