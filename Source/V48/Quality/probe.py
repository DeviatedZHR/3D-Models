"""Quick diagnostic from the packet bytes, without changing the geometry or any thresholds."""
from base import *
def probe(key,c,z,q,ranges,cfg,args):
 a,parts,tracks,src,info=load48(z,c,args.pack)
 m=matrices(a);D=deltas(args.body,key,ranges,len(a))
 o,cam=cameras(a);pack,view,cut,_,_=cfg
 ids=np.arange(len(a)) if not args.frames else np.asarray(args.frames)-1
 def one(i):
  M=m[i]; v=skin(fit(z['p'],parts,i),z['ids'],z['w'],M)
  model.apply(v,tracks.get(i,[]))
  b=shape(skin(q[0],q[1],q[2],M),D,i)
  x=np.vstack((v,b))
  proj=raster(x,*view,o[i],cam[i],W,H,step,cut)
  geo,vis=(None,None)if args.fast else evaluate(x,*pack)
  return proj,geo,vis
 with ThreadPoolExecutor(args.workers) as pool:
  rows=[one(ids[0]),*pool.map(one,ids[1:])]
 proj=np.stack([r[0]for r in rows])
 print(key,'frames',len(ids),'frontDown rearLow total direct%',np.round(denominator(proj),6),flush=True)
 record=dict(projections=proj,frames=ids+1)
 if not args.fast:
  g=np.stack([r[1]for r in rows]);w=np.stack([r[2]for r in rows]);r=w[:,:,:,0].max(2)
  record.update(geometry=g,visibility=w)
  print('8,7>=12',*(int((r[:,cols].max(1)>=12).sum())for cols in [list(range(8)),[0,1,2,3,4,6,7]]))
  for j in [0,3,4,5,6,7,8,11,12,13,14]:
   print(grp[j],(g[:,j,0]>0).sum(),int(g[:,j,0].sum()),int((r[:,j]>=12).sum()),round(r[:,j].max(),2))
 args.out.mkdir(exist_ok=True,parents=True)
 np.savez_compressed(args.out/(key+'.npz'),**record)
if __name__=='__main__':
 ap=argparse.ArgumentParser()
 ap.add_argument('clips',nargs='+')
 ap.add_argument('--pack',type=Path,default=OUT)
 ap.add_argument('--body',type=Path,default=Q/'Anatomy')
 ap.add_argument('--out',type=Path,default=Q/'Scratch/Quality/Trial')
 ap.add_argument('--workers',type=int,default=5)
 ap.add_argument('--frames',type=int,nargs='+')
 ap.add_argument('--fast',action='store_true')
 args=ap.parse_args()
 z=model.load()
 q,files,ranges=surfaces(Q/'Anatomy');cfg=build(z,q)
 for key in args.clips:probe(key,tracks48()[key],z,q,ranges,cfg,args)
