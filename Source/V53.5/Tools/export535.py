import sys,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from build535 import *
from hit535 import tree,hits,selfcheck
def run(sc,objs,export=True):
 t=time.time();nf=172
 p=k.body();T=k.T[(p[k.T,2]>105).all(1)];u=np.load(U5/'shorts.npz')
 w=np.lib.format.open_memmap(U5/'film.npy',mode='w+',dtype='f',shape=(nf,len(k.v)+len(p)+len(u['p']),3))
 old={n:k.v[k.lab==n] for n in ['0972','0973']};valid=k.select(k.head)
 parts='0937 0938 0939 0940 0943 0959 0960 0961 0963 Dress'.split()
 cover=k.F[np.isin(k.fl,parts)];labels=k.lab[cover[:,0]]
 coat=k.F[k.fl=='0940'];dr=k.F[k.fl=='Dress']
 totals=[];head=[];chs=[]
 for f in range(nf):
  activate(sc,f);dg=C.evaluated_depsgraph_get();a={n:coords(o,dg)for n,o in objs.items()}
  v=np.vstack([old[n]if n in old else a[n]for n in k.ids]);P=a['0972'];L=a['0973']
  assert len(P)==len(p) and len(L)==len(u['p'])
  w[f]=np.vstack([v,P,L]);head.append(float(k.lens(v[valid]-k.original(f)[valid]).max()))
  skin=tree(P,T);gar=tree(v,cover);d=tree(v,dr);c=tree(v,coat);short=tree(L,u['f'])
  h=hits(skin,gar);e=hits(d,c)
  keys,cnt=np.unique(labels[h[:,1]],return_counts=True)
  m={str(n):int(j) for n,j in zip(keys,cnt)}
  m.update({'body_short':len(hits(skin,short)),'inner_short':len(hits(short,d)),'inner_coat':len(e)})
  if len(h) or len(e):
   for objs1,inds,key in [(cover,h[:,1],'skin'),(coat,e[:,1],'inner')]:
    if len(inds):
     zz=objs1[inds].mean(1);xyz=k.v[objs1[inds]].mean(1)
     chs.append([f,key,len(inds),xyz.min(0).astype(int).tolist(),xyz.max(0).astype(int).tolist()])
  totals.append(m)
  if f%24==0:print('checked',f,round(time.time()-t,2),m,flush=True)
 w.flush()
 out={'head_max_mm':max(head),'scope':parts,'f':totals,'areas':chs}
 rr.dump(A5/'frames.json',out)
 print('stats',max(head),{i: (sum(bool(t.get(i))for t in totals),max(t.get(i,0)for t in totals))for i in set().union(*totals)},flush=True)
if __name__=='__main__':
 if 'final' in sys.argv:
  bpy.ops.wm.open_mainfile(filepath=str(target535),load_ui=False);sc=next(s for s in B.scenes if s.get('trial')=='T1')
  obs=ids(sc)
  for m in obs['0972'].modifiers:
   if m.type=='MASK':m.show_viewport=False
 else:sc,s1,obs=start()
 run(sc,obs)

