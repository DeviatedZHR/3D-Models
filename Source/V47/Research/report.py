"""Compile an offline, interactive component and skinning audit. Only Keystone geometry used by the viewer."""
from pathlib import Path
import json,sys,base64,hashlib
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
P=Path(__file__).resolve().parent;V=P.parent
load=lambda path:json.loads(path.read_bytes())
rig=load(V/'Motion/rig156.json');bind=1000*np.array([r['pivot']for r in rig]);names=[r['name'] for r in rig]
norm=lambda x:np.linalg.norm(x,axis=-1)
sha=lambda path:hashlib.sha256(path.read_bytes()).hexdigest()
ref=load(P/'sections.json');old=load(P/'old46.json')
S=np.load(P/'Scratch/f46.npz')
data={};summary={};charts={}
def encode(v,t='<u2'):
 return base64.b64encode(np.asarray(v,dtype=t).tobytes()).decode()
def edges(T):
 return np.column_stack((T.ravel(),np.roll(T,1,1).ravel()))
def mesh(name,v,f,t,q,weight,id,reg=None):
 assert len(v)<65535
 v=v.astype(float)*1000
 e=np.vstack((edges(t),edges(q)))
 edge,k,c=np.unique(np.sort(e,axis=1),axis=0,return_counts=True,return_inverse=True);k=k.ravel()
 boundary=edge[c==1];n=len(v)
 A=coo_matrix((np.ones(len(e)),e.T),shape=(n,n))
 component_count,lab=connected_components(A,directed=False)
 adj=np.bincount(k,weights=np.sign(e[:,1]-e[:,0]))
 R=coo_matrix((np.ones(len(boundary)),boundary.T),shape=(n,n));ring=connected_components(R,directed=False)[1];rims=np.bincount(ring);rims=rims[rims>1]
 a,b,d=v[f].transpose(1,0,2)
 N=np.cross(b-a,d-a)
 stats=summary[name]=dict(vertices=len(v),tri=int(len(t)),quad=int(len(q)),triangles=len(f),edges=len(edge),components=int(component_count),euler=int(n-len(edge)+len(t)+len(q)),
   boundary=len(boundary),rims=sorted(rims.tolist()),nonmanifold=int((c>2).sum()),opposing_fault=int(((c==2)&(adj!=0)).sum()),degenerate=int((norm(N)<2e-6).sum()),min_area_mm2=round(norm(N).min()/2,6),height_mm=np.round([v[:,2].min(),v[:,2].max()],3).tolist(),
   duplicate_position_1um=int(n-len(np.unique(np.rint(v*1000),axis=0))),weights_error=float(abs(weight.astype(float).sum(1)-1).max()),groups=int(len(np.unique(id[weight>1e-5]))))
 if 'new' in name:stats['sha256']=sha(V/'Anatomy'/('body.npz' if name=='new' else 'shorts.npz'))
 if component_count==1 and not len(boundary):stats['volume_L']=round((a*np.cross(b,d)).sum()/6.e6,4)
 if reg is not None:
  pair,m=np.unique(np.sort(reg[edge],axis=1),axis=0,return_counts=True)
  stats['connections']={str(a)+'-'+str(b):int(n)for (a,b),n in zip(pair,m) if a!=b}
 W=np.zeros((n,len(bind)));np.add.at(W,(np.arange(n)[:,None],id),weight)
 stats['multi']=int(((W>.005).sum(1)>=2).sum())
 data[name]=dict(p=encode(v*.001,'<f4'),f=encode(f),e=encode(edge),b=encode(boundary),m=encode(np.rint(W.max(1)*255),'u1'))
 if name!='new':return
 stats['seam_count']=int((reg[edge[:,0]]!=reg[edge[:,1]]).sum())
 stats['raw_hands']={str(s):int((reg==s).sum())for s in [8,9]}
 r=load(V/'Motion/rig156.json')
 for j,nextj in [(37,38),(39,40),(41,45),(101,102),(103,104),(105,106)]:
  d=bind[nextj]-bind[j];d/=norm(d);off=(v-bind[j])@d
  zone=(norm(v-bind[j]-off[:,None]*d)<116)&(v[:,0]>=0.)
  bins=[]
  for l in np.arange(-90,91,20):
   ix=np.flatnonzero(zone&(off>=l-10)&(off<l+10))
   if len(ix)==0:continue
   w=W[ix].mean(0)
   bins.append(dict(offset_mm=int(l),n=len(ix),mean={names[g]:round(float(w[g]),5)for g in np.argsort(-w)if w[g]>.0001},multibone=int(((W[ix]>.005).sum(1)>1).sum())))
  charts.setdefault(names[j][4:],{})['V47']=bins
 # Ring-level evidence, excluding radial poles and repeated seam candidates.
 ringdata=np.load(V/'Anatomy/rings.npz')
 records=stats['rings']={}
 for key in ['leg0','leg1','arm0','arm1']:
  rec=records[key]=[]
  for h in ringdata[key]:
   x=v[h];m=W[h].mean(0)
   rec.append(dict(n=len(h),z_mm=round(x[:,2].mean(),3),perimeter_mm=round(norm(x-np.roll(x,1,axis=0)).sum(),3),mean={names[i]:round(float(m[i]),6) for i in np.argsort(-m)if m[i]>.0001}))
def take(d,k):
 args=[d[k+z]for z in ('pos','faces')]
 mesh(k,*args,d[k+'faces'],np.zeros((0,4),'i'),d[k+'weights'],d[k+'ids'])
for k in ['559','844','848','849','850','971','959','960','961','962','963','964']:take(S,k)
for name,id in [('new','body'),('newshorts','shorts')]:
 d=np.load(V/'Anatomy'/(id+'.npz'))
 mesh(name,d['pos'],d['faces'],d['tri'],d['quad'],d['weights'],d['ids'],d['region'])
if summary['new']['components']!=1 or summary['new']['boundary']!=0:raise ValueError('Broken body connection')
if summary['newshorts']['components']!=1 or len(summary['newshorts']['rims'])!=3:raise ValueError('Shorts rims')
refdata=[]
for k,v in ref.items():
 for n in ('1722','1676','2820'):
  if n not in v:continue
  r=v[n];label={'1722':'女管理员','1676':'佩丽卡','2820':'佩丽卡'}[n]
  for t in r['slices']:
   charts[t['joint']][label]=t['bands']
  refdata.append(dict(name=k,label=label,part=['腰腿','胸肩上肢']['body' in k],raw=v['raw_components'],n=int(n),vertices=r['vertices'],rawVertices=r['raw_vertices'],pieces=r['raw_polygons'],rim=r['boundary_components'],multi=r['weights']['multibone'],pairs=r['seam_pairs'],diff=r['seam_max_weight_delta']))
summary['profile']=charts
summary['reference']=refdata
frames=[dict(p=v['self_pairs'],b=v['shorts_pairs'],a=v['pants_normal_rays']['outward_gt1'],d=v['pants_normal_rays']['outward_gt5'])for v in old['samples']]
assert len(frames)==125
out=dict(old=old['bind'],frames=frames,stats=summary)
(P/'keystone.json').write_text(json.dumps(summary,ensure_ascii=False,indent=1),'utf8')
vendor=V/'Site/vendor'
html=(P/'compare.in').read_text('utf8').replace('__SCRIPT__',(P/'viewer.js').read_text('utf8'))
script='<script>/*'+(vendor/'LICENSE').read_text('utf8')+'*/\n'+(vendor/'three.js').read_text('utf8').replace('export default THREE;','')+'</script>'
template=html.replace('__LIB__',script).replace('__DATA__',json.dumps(out,ensure_ascii=False,separators=(',',':'))).replace('__MESH__',json.dumps(data,separators=(',',':')))
(P/'基石少女-V47-技术结构对照.html').write_text(template,'utf8')
print(len(template),summary['new']['vertices'],summary['new']['triangles'],summary['new']['boundary'],summary['newshorts']['rims'])

