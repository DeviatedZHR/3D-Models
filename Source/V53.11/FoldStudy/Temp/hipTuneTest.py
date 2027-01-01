from pathlib import Path
import sys
R=Path(__file__).resolve().parents[3]
sys.path[:0]=[str(R/'V53.11/FoldStudy/Tools')]+[str(R/('V53.'+str(n))/'Tools')for n in range(11,4,-1)]
from base5311 import *
import hip
U=R11/'FoldStudy'/'Temp'
sc,oo,src=get5311('Y3')
activate(sc,0)
hip.Path=lambda n:U/"hipTune.py"
hip.apply(sc,oo,src)
for m in list(oo['0972'].modifiers):
 if m.type=='MASK':oo['0972'].modifiers.remove(m)
keys='0972 0973 Dress 0940'.split()
def inspect(f):
 C.view_layer.update()
 obj=parts(oo,C.evaluated_depsgraph_get(),keys)
 v,t=obj['0972'];q,r=obj['0973']
 t=t[(orig['0972'][0][t,2].min(1)<1180)&(orig['0972'][0][t,2].max(1)>645)&(np.abs(orig['0972'][0][t,0]).min(1)<190)]
 a=tree(v,t);b=tree(q,r)
 sh=selfcheck(a,t)
 active={}
 if len(sh):active['self']=sh
 sh=selfcheck(b,r)
 if len(sh):active['short']=sh
 for n in keys[1:]:
  tr=b if n=='0973'else tree(*obj[n])
  hit=hits(a,tr)
  if len(hit):active['s'+n]=hit
  if n in ('Dress','0940'):
   hit=hits(b,tr)
   if len(hit):active['q'+n]=hit
 data={n:len(p)for n,p in active.items()}
 if 'debug' in sys.argv:
  for n,p in active.items():
   ids=np.unique(t[np.array(p)[:,0]])if n[0]=='s' and n!='short' else np.unique(r[np.array(p)[:,0]])
   co=orig[n[0]=='s' and n!='short' and '0972' or '0973'][0][ids]
   print(n,len(p),co.min(0).round(1),co.max(0).round(1),ids[:8])
   if n=='s0973':
    co=orig['0973'][0][np.unique(r[np.array(p)[:,1]])]
    print(' shorts',co.min(0).round(1),co.max(0).round(1))
 return data,obj
orig=parts(oo,C.evaluated_depsgraph_get(),keys)
log={};vals={}
for f in (range(172)if 'all' in sys.argv else ([160]if 'fast' in sys.argv else [0,140,146,150,152,154,155,156,157,158,159,160,161,162,163,164,166,171])):
 activate(sc,f);data,obj=inspect(f)
 if data or f in (150,160):print(f,data,np.array([k.value for k in oo['0972'].data.shape_keys.key_blocks]).round(3),flush=True)
 vals['b'+str(f)]=obj['0972'][0];vals['s'+str(f)]=obj['0973'][0];log[str(f)]=data
np.savez(U/('hipTest'+sys.argv[-1]+'.npz'),**vals)
(U/('hipTest'+sys.argv[-1]+'.json')).write_text(json.dumps(dict(frames=log),ensure_ascii=False),encoding='utf8')
