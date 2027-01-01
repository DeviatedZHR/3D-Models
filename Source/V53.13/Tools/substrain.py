from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).parent))
from b13 import *
from measure import lines,lens
bpy.ops.wm.open_mainfile(filepath=str(p13),load_ui=False)
out={}
for label in ('Z1','A1'):
 sc=next(s for s in B.scenes if s.get('trial')==label);activate(sc,0);oo=ids(sc)
 rows={};rest={};out[label]=rows
 for j in [0,*range(130*8,171*8+1)]:
  sc.frame_set(j//8,subframe=j%8*.125);dg=C.evaluated_depsgraph_get()
  a=rows[str(j/8)]={}
  for lab in ['Dress','0940','0973']:
   v,t=indexed(oo[lab],dg)[:2] if lab=='0940' else geom(oo[lab],dg)
   if not j:
    e=k.edges(t) if lab!='0973' else k.edges(np.load(k.U/'shorts.npz')['f'])
    if lab!='0973':e=e[v[e,2].mean(1)<1080]
    ll=np.linalg.norm(v[e[:,0]]-v[e[:,1]],axis=1)
    rest[lab]=(e,ll,lines(v,t) if lab!='0973' else {})
   e,ll,ls=rest[lab];r=np.linalg.norm(v[e[:,0]]-v[e[:,1]],axis=1)/ll
   val=a[lab]={'all':round(float(r.max()),6),'max':round(float(r[ll>1].max() if lab!='0973' else r.max()),6)}
   if ls:
    q=lens(v,ls)
    for key in ['H','V']:
     if not j:val[key]=[x for s,x in q.items()if s[0]==key and x>150]
     else:
      tot=sum(x for s,x in q.items()if s[0]==key and s in keep[lab])
      val[key]=round(float(tot/sum(rows['0.0'][lab][key])-1),7)
    if not j:
     if lab=='Dress':keep={}
     keep[lab]=[s for s,x in q.items()if x>150]
  if j%160==0:print(label,j/8,flush=True)
 del rows['0.0']
(audit/'substrain.json').write_text(json.dumps(out,allow_nan=False))

