from forest import Forest,D
import json,time,hashlib
for n,s,ticks in [(24,7,180),(48,9,150)]:
 last=None;report={}
 for shared in (False,True):
  f=Forest(True,shared,s,n);start=time.perf_counter();r=f.run(ticks);elapsed=time.perf_counter()-start
  ds=hashlib.sha256(json.dumps(r,sort_keys=True,separators=(',',':')).encode()).hexdigest()
  if last is not None:assert ds==last
  last=ds
  key='shared' if shared else 'direct'
  report[key]={'elapsed_with_audit_sec':elapsed,'digest':ds,'live':len(f.nodes),'ever_created':f.next,'cut_count':len(f.cuts),'reuse':f.hits,'miss':f.miss,'field_scan':f.index_scans,'field_updates':f.index_updates,'organ_ticks':sum(x['live']for x in r['ledger']),'flights':sum(x['flight_count']for x in r['ledger']),'direction_counterfactual':r['counterfactual']}
  print(n,key,report[key],flush=True)
  if shared:
   # geometry snapshots only for rendering; full audit digest can be regenerated.
   (D/'results'/f'scale-{n}.json').write_text(json.dumps({k:r[k]for k in ('specs','snapshots','cuts')},separators=(',',':')))
  del r,f
 (D/'results'/f'scale-{n}-summary.json').write_text(json.dumps(report,indent=2))
