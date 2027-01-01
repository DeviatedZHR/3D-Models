from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base541 import *
from b16 import geom,tree,hits,selfcheck
R=ROOT541;T=R/'Temp'
h=hashlib.sha256(out.read_bytes()).hexdigest()
tag=sys.argv[-1]
s,o=load541('B1',out);b16.activate(s,171);dg=C.evaluated_depsgraph_get()
if tag=='trial':
 import tieFinish
 tieFinish.apply(s,o)
 if s.frame_current!=171:s.frame_set(171)
data={}
keys=['Metal','Seat','Pin','0948','0949','0950','0940','0937','0943','Dress','0972','0938','0939']
for k in ['0948','0949','0950']:
 ob=o[k]
 print(k,'weights',flush=True)
 for v in ob.data.vertices:
  if v.index%12==0 or v.index in [154, 178, 140, 190]:print(v.index,[(ob.vertex_groups[x.group].name,round(x.weight,3))for x in v.groups if x.weight>.005])
rows=[];refs=np.load(T/'tiePoints.npz')
for i in [171]+list(range(171)):
 s.frame_set(i);dg=C.evaluated_depsgraph_get()
 vals={k:geom(o[k],dg)for k in keys}
 for k in keys[:9]:
  v,f=vals[k]
  data.setdefault(k+'p',[]).append(v.astype('f'))
  if i==171:data[k+'f']=f
 trees={k:tree(*vals[k]) for k in keys}
 row={'frame':i}
 for j,k in enumerate(keys[3:6]):
  row[k+':self']=len(selfcheck(trees[k],refs[k+'w'][vals[k][1]]))
  if i==171:print('delta',k,np.max(np.abs(vals[k][0]-refs[k])),flush=True)
  for q in keys:
   if q in keys[3:4+j]:continue
   contacts=hits(trees[k],trees[q])
   row[k+':'+q]=len(contacts)
   if i==171 and len(contacts):print('contacts',k,q,len(contacts),contacts[:3],flush=True)
 rows.append(row)
 if i%30==0 or i==171 or (tag=='trial' and any(val for key,val in row.items()if key!='frame')):print(i,{k:v for k,v in row.items()if v},flush=True)
for k in keys[:9]:data[k+'p']=np.roll(np.stack(data[k+'p']),-1,axis=0)
np.savez(T/f'tieAction{tag}.npz',**data,sha=h)
(T/f'tieAction{tag}.json').write_text(json.dumps(rows,indent=1))
