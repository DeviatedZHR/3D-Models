from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base541 import *
s,o=load541('B1',out)
T=ROOT541/'Temp'

import wireFinish,time
from mathutils import Vector
def get(k,dg):
 return b16.geom(o[k],dg)
sha=hashlib.sha256(out.read_bytes()).hexdigest()
ref=np.load(T/'wireBase.npz')
cfg=np.load(ROOT541/'Tools/wireFinish.npz')
old=np.load(T/'cuffCache.npz')
mask=np.zeros(1066,bool);mask[cfg['pick']]=True
now='final'in sys.argv
if not now:wireFinish.apply(s,o)
s.frame_set(171);dg=C.evaluated_depsgraph_get()
wire,tri=get('0956',dg);print('start diff mm',np.linalg.norm(wire[mask]-cfg['solved'],axis=1).max(),flush=True)
assert np.max(np.abs(wire[mask]-cfg['solved']))<.001
t=tri[mask[tri].all(1)];st=tri[~mask[tri].any(1)]
assert len(t)+len(st)==len(tri)
def norm(x):return np.linalg.norm(x,axis=-1)
def nonseam(f,p):
 q=np.asarray(b16.selfcheck(b16.tree(p,f),f),int).reshape(-1,2)
 return int(sum(norm(p[f[q[:,0]]][:,:,None]-p[f[q[:,1]]][:,None,:]).min((1,2))>.01)) if len(q) else 0
def edge(p,t):return norm(p[t]-np.roll(p[t],1,1))
refedge=edge(ref['0956'],t);after=edge(wire,t)
profile=after/refedge
print('wire faces',len(t),'star',len(st),'intrinsic self',nonseam(t,wire),nonseam(t,ref['0956']),'rest edge ratio',profile.min(),profile.max(),flush=True)
c0=dict(hash=sha,formal=now,source='970a598f',point_count=int(sum(mask)),triangle_count=len(t),edges=[profile.min(),profile.max()],frame_order=['wire to 0942','wire to 0939','wire to 0936','wire to 0956 stars','0956 stars to 0942','0955 stars to 0941','wire self, seams under 0.01mm excluded','wire to body'],frames={})
q=list(dict.fromkeys([171,37,130,160,122,0,1,21,20,38,52,59,90,121,129,131,150,159,166,170,*range(172)]))
q.extend([j+n/8 for n in [1,4,7] for j in [0,19,20,36,37,54,90,121,122,129,130,149,159,160,170]])
if 'few'in sys.argv:q=q[:8]
for iq,u in enumerate(q):
 s.frame_set(int(u),subframe=u-int(u));dg=C.evaluated_depsgraph_get()
 x,f=get('0956',dg);wf=f[mask[f].all(1)];sf=f[~mask[f].any(1)]
 tw=b16.tree(x,wf);ts=b16.tree(x,sf)
 cuff,fc=get('0942',dg);tc=b16.tree(cuff,fc)
 arm,fa=get('0939',dg);ta=b16.tree(arm,fa)
 inner,fi=get('0936',dg)
 other,ot=get('0955',dg);otherc,oct=get('0941',dg)
 body,fb=get('0972',dg);pts=body[fb]
 box=np.all((pts.min(1)<x[mask].max(0)+.1)&(pts.max(1)>x[mask].min(0)-.1),1)
 hits=lambda a,b:len(b16.hits(a,b))
 ints=[hits(tw,tc),hits(tw,ta),hits(tw,b16.tree(inner,fi)),hits(tw,ts),hits(ts,tc),hits(b16.tree(other,ot),b16.tree(otherc,oct)),nonseam(wf,x),hits(tw,b16.tree(body,fb[box])) if box.any()else 0]
 dmin=min(tc.find_nearest(Vector(pt))[3] for pt in x[mask])
 before=None
 if isinstance(u,int):
  ov=old['0956'][u]
  before=hits(tc,b16.tree(ov,wf))
 shape=abs(edge(x,t)-after).max()
 first=norm(x[mask]-cuff[0]).max()
 c0['frames'][str(u)]=dict(intersections=ints,prior_wire_cuff=before,min_vertex_to_cuff_mm=dmin,edge_drift_mm=shape)
 if iq%25==0 or iq<9 or sum(ints):print(iq,u,ints,before,round(dmin,4),round(shape,6),flush=True)
rows=list(c0['frames'].values());c0.update(integer_count=sum(isinstance(z,int)for z in q),subframes=sum(not isinstance(z,int)for z in q),totals=np.sum([r['intersections']for r in rows],axis=0).tolist(),max_edge_drift_mm=max(r['edge_drift_mm']for r in rows),min_vertex_to_cuff_mm=min(r['min_vertex_to_cuff_mm']for r in rows),prior_whole_frames_with_crossing=sum((r['prior_wire_cuff'] or 0)>0 for r in rows))
print('RESULT',{k:v for k,v in c0.items()if k!='frames'},flush=True)
(T/('wireFormal.json' if now else 'wireTrial.json')).write_text(json.dumps(c0,indent=1),'utf8')

