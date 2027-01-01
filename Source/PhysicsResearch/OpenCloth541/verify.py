"""Independent Blender audit. All quantities in mm. Intersections use current evaluated triangles."""
import numpy as np,bpy,sys,csv,json,time
from pathlib import Path
from mathutils.bvhtree import BVHTree
R=Path(__file__).resolve().parent
T=R/'Temp'
out=R/'Results';out.mkdir(exist_ok=True)
def read(k):return dict(np.load(T/(k+'.npz')))
def frame(f,i):return f[i] if f.ndim==3 else f
A,B='in','out';C=[A,B]
def tree(v,f):return BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True)
def selfhit(b,f):
 return sum(i<j and not set(f[i])&set(f[j]) for i,j in b.overlap(b))
def points(x,y,xx,yy):
 d=1e6;details=None
 for k,w,other,flip in [(x,xx,yy,False),(y,yy,xx,True)]:
  for idx in np.unique(k[1]):
   p=k[0][idx]
   a,_,j,s=other.find_nearest(p,d)
   if s!=None and s<d:
    d=s
    details=(int(idx),int(j),flip,list(a),p.tolist())
 return d,details
def raw(k,fr):
 x=full[k];return x['p'][fr],frame(x['f'],fr)
def patch(k,v,f,cut):
 ok=full[k]['p'][-1,f,2].max(1)<cut
 return v,f[ok]
def projected(name,fr,k):
 v,f=raw(k,fr)
 if name=='baseline':return v,f
 a=pr[k];q=a['orig'];w=v.copy()
 if 'delta' in sol:
  if k=='out':w[sol['ids']]+=sol['delta'][fr-st]
 else:
  shift=sol[k][fr-st]-a['p'][fr]
  w[q]+=((shift[a['neigh']]*a['weights'][:,:,None]).sum(1)*a['blend'][:,None]).astype('f')
 return w,f
def counts(a,b):return len(a.overlap(b))
def measure(name,fr,others):
 parts={k:projected(name,fr,k)for k in C}
 row={'fr':fr}
 if name!='baseline' and 'delta' not in sol:
  m={k:tree(sol[k][fr-st],pr[k]['f']) for k in C}
  mid=tree(*raw('mid',fr));row['p_middle']=sum(counts(m[k],mid) for k in C)
  col=tree(pr['col']['p'][fr],pr['col']['f'])
  row.update(p_layer=counts(m[A],m[B]),p_self=sum(selfhit(m[k],pr[k]['f'])for k in C),p_body=sum(counts(m[k],col)for k in C))
 # Include triangles through the transition, including boundary triangles at the extraction level.
 p={k:patch(k,*parts[k],1035.)for k in C};b={k:tree(*p[k])for k in C}
 row.update(layer=counts(b[A],b[B]),self_in=selfhit(b[A],p[A][1]),self_out=selfhit(b[B],p[B][1]))
 row['out_middle']=counts(b[B],others['mid'])
 for g,keys in [('body',['body','short']),('decor',['side','turn','mid','flap'])]:
  row[g]=sum(counts(b[k],others[r])for k in C for r in keys)
 small={k:patch(k,*parts[k],965.)for k in C}
 x=small[A];y=small[B]
 d,h=points(x,y,tree(*x),tree(*y))
 row['vf']=round(d,6);row['hit965']=counts(tree(*x),tree(*y))
 if d<1.85 and name in ['baseline','guard','guard2']:
  i,j,flip,a,q=h
  det.setdefault(name,{})[fr]={'id':i,'face':(x if flip else y)[1][j].tolist(),'out_sample':flip,'closest':a,'vertex':q,'mm':d}
 for k in C:
  v=parts[k][0];z=full[k]['p'][fr];r=pr[k]['orig']
  dev=np.linalg.norm(v[r]-z[r],axis=1)
  row[k+'_max']=round(float(dev.max()),5);row[k+'_p95']=round(float(np.percentile(dev,95)),5)
  e=ed[k]
  def length(z):return np.linalg.norm(z[e[:,0]]-z[e[:,1]],axis=1)
  ratio=length(v)/np.maximum(length(z),1e-6)
  row[k+'_edge']=round(float(np.max(abs(ratio-1))),6)
  row[k+'_stretch95']=round(float(np.percentile(length(v)/rest[k],95)),6)
 return row
def init():
 global full,pr,ed,rest
 full={k:read(k) for k in C+['body','short','side','turn','mid','flap']}
 pr={k:read('pr_'+k) for k in C+['col']}
 ed={};rest={}
 for k in C:
  v,f=patch(k,*raw(k,171),1000.)
  e=np.unique(np.sort(np.concatenate([f[:,[j,j-1]]for j in range(3)]),axis=1),axis=0)
  ed[k]=e;rest[k]=np.linalg.norm(v[e[:,0]]-v[e[:,1]],axis=1)
def setup(name):
 global sol,st
 sol={} if name=='baseline' else read(('ppf/'if name.startswith('ppf') else '')+name)
 st=int(sol.get('start',0));return st,int(sol.get('end',171))
det={}
if __name__=='__main__':
 init()
 for name in sys.argv[sys.argv.index('--')+1:]:
  start,end=setup(name);rows=[]; t=time.perf_counter()
  for fr in range(start,end+1):
   obs={k:tree(*raw(k,fr))for k in full if k not in C}
   rows.append(measure(name,fr,obs))
  with (out/(name+'.csv')).open('w',newline='')as f:
   w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
  if name in det:(out/(name+'_closest.json')).write_text(json.dumps(det[name],indent=1))
  print(name,len(rows),'elapsed',round(time.perf_counter()-t,2),'hits by frames',{k:sum(r[k]>0 for r in rows)for k in rows[0]if k not in ('fr','vf') and not k.startswith(('in_','out_'))},'min',min(r['vf'] for r in rows),'max',max(max(r['in_max'],r['out_max'])for r in rows),flush=True)