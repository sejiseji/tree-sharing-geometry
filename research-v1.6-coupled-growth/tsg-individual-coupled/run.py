from model import *
OUT=D/'results';cut=205
report={}
for label,stress in [('normal',False),('stress',True)]:
 a=run(stress,cut=cut,fast=False);b=run(stress,cut=cut,fast=True)
 assert a['trace']==b['trace'] and a['stage']==b['stage'] and a['snapshots']==b['snapshots']
 assert b['finished'] and all(b['stage'][i]==(0 if i in removed else stages[i])for i in range(N))
 rec={k:v for k,v in b.items() if k not in ('trace','snapshots','stage')}
 rec.update(direct_scans=a['scans'],direct_sec=a['elapsed'],grants=sum(len(r['grants'])for r in b['trace']),radial_paid=sum(sum(r['radial_paid'])for r in b['trace']))
 (OUT/(label+'.json')).write_text(json.dumps({'trace':b['trace'],'snapshots':b['snapshots']},separators=(',',':')))
 report[label]=rec
 print(label,rec,flush=True)
(OUT/'extended-catalog.json').write_text(json.dumps(C,separators=(',',':')))
(OUT/'summary.json').write_text(json.dumps({'cut':cut,'base_organs':BASE_N,'removed':len(removed),'new':N-BASE_N,'role_names':['root','trunk','crown'],'scenarios':report},indent=2))
a,b=[json.loads((OUT/(x+'.json')).read_text())['trace']for x in ('normal','stress')]
for t in (24,52,72,96,120,145,180,192,195,204,206,217,235,257,265,295,min(len(a),len(b))):
 if t<=min(len(a),len(b)):
  p,q=a[t-1],b[t-1]
  print(t,'middle stages',p['stages'][1],q['stages'][1],'radial',p['radial'][1],q['radial'][1],'water',p['water'][1],q['water'][1],'new stages',p['new_stages'],q['new_stages'],flush=True)
