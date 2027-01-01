"""Replay and measure temporal changes on every published vertex in the garment groups."""
from base import *
from scipy.spatial import cKDTree
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components
import csv
from depth import put
cloth_ids=[938,939,940,941,942,944,946]
adjacent={951:[940,944,946],952:[940,946],953:[940,946],954:[938,939,941,942],955:[938,941],956:[939,942],957:[940,945,946,947],958:[937,940,946,947]}
ids=cloth_ids+[948,949,950]+list(adjacent)+[959,960]
def length(p):
 return np.sqrt(np.einsum('...i,...i->...',p,p))
def buildspec(z):
 v,objects=z['p'],z['obj'];t=z['collision'][0];oi=objects[t[:,0]]
 indexes={int(k):np.flatnonzero(objects==k)for k in np.unique(objects)}
 score={};anchors={};seam={}
 for k in ids:
  idx=indexes[k]
  _,ref,back=np.unique(v[idx].round(3),axis=0,return_index=True,return_inverse=True)
  a=idx
  b=idx[ref[back.ravel()]]
  valid=a!=b
  seam[k]=(a[valid],b[valid])
  tri=t[oi==k].astype('i')
  a,b,c=v[tri].transpose(1,0,2)
  tri=tri[length(np.cross(b-a,c-a))>1.e-10]
  score[k]=rig.stats_q((v,None,None,tri,None))
  if k in adjacent:
   target=np.flatnonzero(np.isin(objects,adjacent[k]))
   e=tri[:,[[0,1],[1,2],[2,0]]].reshape(-1,2)
   local=idx[0]
   inv=back.ravel()
   edge=inv[e-local]
   n,label=connected_components(csr_matrix((np.ones(len(e)),edge.T),shape=(len(ref),)*2),directed=False)
   d,j=cKDTree(v[target]).query(v[idx]);m=label[inv]
   # Include the original closest vertex pair per connected island, retaining all ties by object index.
   g=np.lexsort((idx,d,m));sel=g[np.r_[True,m[g[1:]]!=m[g[:-1]]]]
   anchors[k]=(idx[sel],target[j[sel]],d[sel])
 return indexes,score,anchors,seam
@njit(cache=True,nogil=True)
def kinematics(v,u,a,b,c,d):
 result=np.zeros(9)
 for j in range(len(v)):
  x=y=z=q=r=s=t=w=0.
  for h in range(3):
   dv=v[j,h]-u[j,h]
   va=v[j,h]-a[j,h]
   vb=va-a[j,h]+b[j,h]
   press=dv-a[j,h]+c[j,h]
   jerk=press-a[j,h]+c[j,h]+b[j,h]-d[j,h]
   x+=dv*dv;y+=va*va;z+=vb*vb;q+=press*press;r+=jerk*jerk
  if x>result[0]:result[0]=x;result[5]=j
  if y>result[1]:result[1]=y;result[6]=j
  if z>result[2]:result[2]=z;result[7]=j
  if q>result[3]:result[3]=q;result[8]=j
  result[4]=max(result[4],r)
 for i in range(5):result[i]=np.sqrt(result[i])
 return result
STATS=['correction','travel','travel_d2','deltaStep','delta_d2','correctionIndex','travelIndex','travel_d2Index','deltaStepIndex','speed','acceleration','weldGap','attachment','attachmentMin','attachmentMax']+rig.SCORES
def process(z,spec,key,clip,out,old):
 indexes,score,anchors,seam=spec
 pack=site/'v47' if old else OUT
 path,anim=anim48(clip)
 n=len(anim)
 A=matrices(anim)
 if key=='legacy':
  _,parts,tracks,src,info=load48(z,clip,pack)
  poseTracks={};collisionTracks=tracks
 else:
  parts=None
  poseTracks=decode(pack/(key+'-pose.gz'),z['obj'],n)[0]
  collisionTracks=decode(pack/(key+'-collision.gz'),z['obj'],n)[0]
 cache=Q/'Scratch'/(('probe_'if old else'joint_')+key+'.npz')
 packed=P/'Stages'/cache.name
 stage={}
 if key in ['seat','soft']:
  if cache.is_file():
   source=np.load(cache)
   stage={k:source[k]for k in source if k.startswith(('pre','fit'))}
   if out in [P/'Baseline'/'Trace',P/'Final'/'Trace']:
    packed.parent.mkdir(parents=True,exist_ok=True)
    # Byte shuffle in channel order, no loss of the original intermediate coordinates.
    np.savez_compressed(packed,**{k:np.ascontiguousarray(np.moveaxis(a.view('u1').reshape(a.shape+(4,)),-1,0))for k,a in stage.items()})
  assert packed.is_file() or stage
  if packed.is_file()and (out in [P/'Baseline'/'Trace',P/'Final'/'Trace']or not stage):
   raw=np.load(packed)
   decoded={k:np.ascontiguousarray(np.moveaxis(raw[k],0,-1)).view('f').reshape(raw[k].shape[1:])for k in raw}
   assert not stage or all(np.array_equal(stage[k],decoded[k]) for k in stage)
   stage=decoded
 usepre=stage and all('pre'+str(k)in stage for k in (938,939,940,944,946))
 layers=['raw','pose','auto'] if key!='legacy' else ['raw','auto']
 if usepre:layers=['raw','pose','pre']+([]if old else ['fit'])+['auto']
 avail=np.array([[s not in ('pre','fit') or s+str(k)in stage for k in ids]for s in layers])
 prev={}
 data=np.zeros((n,len(layers),len(ids),len(STATS)))
 monitor=np.empty((n,len(layers),6))
 for i,M in enumerate(A):
  if key=='legacy' and i==576:prev.clear()
  v=skin(fit(z['p'],parts,i),z['ids'],z['w'],M)
  posed=model.apply(v.copy(),poseTracks.get(i,[]))
  final=model.apply(posed.copy(),collisionTracks.get(i,[]))
  X={'raw':v,'pose':posed,'auto':final}
  if usepre:
   X['pre']=final.copy();X['fit']=final.copy()
   for k in ids:
    idx=indexes[k]
    for name in ('pre','fit'):
     if name+str(k)not in stage:continue
     sub=stage[name+str(k)][i]
     assert sub.shape==(len(idx),3)
     X[name][idx]=sub*1000.
  for j,layer in enumerate(layers):
   w=X[layer]
   last=prev.get(layer,[])
   f=last[-1]if last else (w,v);g=last[-2]if len(last)>1 else f
   spot=indexes[944][1122]
   monitor[i,j]=np.r_[w[spot],w[spot]-v[spot]]
   for l,k in enumerate(ids):
    if not avail[j,l]:continue
    idx=indexes[k]
    r=slice(idx[0],idx[-1]+1)
    values=kinematics(w[r],v[r],f[0][r],g[0][r],f[1][r],g[1][r])
    if len(last)<2:values[2]=0;values[4]=0
    a,b=seam[k];gap=length(w[a]-w[b]).max(initial=0.)
    flex=[0.,0.,0.]
    if k in anchors:
     a,b,d=anchors[k]
     miss=length(w[a]-w[b])-d
     flex=[abs(miss).max(),miss.min(),miss.max()]
    t,norm,adj,e,L=score[k]
    quality=cloth(w,t,M,z['ids'],z['w'],norm,adj)+rig.measure_shape(w,t,norm,e,L)
    data[i,j,l]=[*values,values[1]*24,values[2]*576,gap,*flex,*quality]
   prev[layer]=last[-1:]+[(w,v)]
 out.mkdir(exist_ok=True,parents=True)
 assert np.isfinite(data).all()
 data[:,~avail]=np.nan
 monitor[:,~avail[:,ids.index(944)]]=np.nan
 np.savez_compressed(out/(key+'.npz'),available=avail,stages=layers,scores=STATS,data=data,idx=ids,monitor=monitor)
 print(key,round(float(data[:,-1,:,0].max()),2),round(float(data[:,-1,:,11].max()),4),len(layers),flush=True)
 if key in ['seat','soft','wrist','overhead','rise']:
  table=[];focus=[]
  for i in range(n):
   for j,s in enumerate(layers):
    h=monitor[i,j];d=h[3:];prev=monitor[max(i-1,0),j];delta=d-prev[3:];step=h[:3]-prev[:3]
    if avail[j,ids.index(944)]:focus.append([key,i+1,s,*h.tolist(),float(length(d)),float(length(delta)),float(length(step))])
    if key in ('seat','soft'):
     for l,k in enumerate(ids):
      if avail[j,l]:table.append([key,i+1,s,k,*[round(x,6)for x in data[i,j,l].tolist()]])
  if table:put(out,key+'-layers.csv',['clip','F','stage','id',*STATS],table)
  if key=='seat':put(out,'0944-1122.csv',['clip','F','stage','x','y','z','dx','dy','dz','norm','deltaStep','travel'],focus)
def main():
 ap=argparse.ArgumentParser();ap.add_argument('clips',nargs='+');ap.add_argument('--old',action='store_true');ap.add_argument('--force',action='store_true')
 ap.add_argument('--dest',type=Path);args=ap.parse_args();z=model.load();spec=buildspec(z);out=P/('Baseline'if args.old else 'Final')/'Trace'
 if args.dest:out=args.dest
 standard=list(clips())
 tracks=tracks48()
 for name in args.clips:
  for k in standard if name=='previous' else [name]:
   if not args.force and (out/(k+'.npz')).exists():continue
   c=tracks.get(k)
   if not c:
    file=Q/'Blind'/(k+'.bin');c=dict(id=k,folder=file.parent,frames=file.stat().st_size//4368,fps=24)
   process(z,spec,k,c,out,args.old)
if __name__=='__main__':main()

