from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent))
from b16 import *
label='D1'
s,o,src=get16()
shard=int(sys.argv[-2]);count=int(sys.argv[-1])
obs="0610 0727 0611 0728 0612 0729 Facing Dress 0940 0972 0973 Cascade Middle Turn 0953".split()
issues=[];rows=[]
import time,hashlib
stamp=hashlib.sha256(p16.read_bytes()).hexdigest()
place=temp/('study_'+stamp[:10]);place.mkdir(exist_ok=True)
pool=np.load(home.parent/'V53.14/Temp/showTargetsB1.npz')
pick=np.r_[np.arange(1950),np.arange(7010,len(pool['faces']))]
srcface=pool['faces'][pick]-len(k.v);weights=pool['bary'][pick]
assert srcface.min()>=0
clip=o['0972'].copy()
for m in list(clip.modifiers):
 if m.type=='MASK':clip.modifiers.remove(m)
s.collection.objects.link(clip)
extras=[ex for ex in s.objects if ex.get('waist13') or ex.get('binding13')]
assert len(extras)>=1
start=time.monotonic()
for ij in range(shard,1369,count):
 f=ij/8
 file=place/f'{ij}.npz';rec=place/f'{ij}.json'
 if file.exists() and rec.exists():
  q,err=json.loads(rec.read_text());rows.append(q)
  if err:issues.append([f,err])
  continue
 s.frame_set(int(f),subframe=float(f%1));dg=C.evaluated_depsgraph_get()
 obj=parts(o,dg,obs);tr={n:tree(v,t)for n,(v,t)in obj.items()}
 q={'frame':f}
 for ex in s.objects:
  if ex.get('binding13'):
   vp,fp=geom(ex,dg);bt=tree(vp,fp)
   for name in ['0972','0940']:
    q['binding_'+name]=len(hits(bt,tr[name]))
   q['binding_self']=len(selfcheck(bt,fp))
   if 'Facing' in o:q['binding_Facing']=len(hits(bt,tree(*geom(o['Facing'],dg))))
  if not ex.get('waist13'):continue
  vp,fp=geom(ex,dg);bt=tree(vp,fp)
  for name in ['Dress','0940','0972','0973','Cascade','Middle','Turn']:
   q['lining_'+name]=len(hits(bt,tr[name]))
  q['lining_self']=len(selfcheck(bt,fp))
 for n in ['Dress','0940','0973','Cascade']:
  p,t=obj[n];z=selfcheck(tr[n],t)
  if len(z):
   l,h=t[z[:,0]],t[z[:,1]];z=z[np.linalg.norm(p[l[:,:,None]]-p[h[:,None,:]],axis=3).min((1,2))>.0005]
  q[n]=len(z)
 for a,b in [('Dress','Facing'),('Dress','0940'),('Dress','0972'),('Dress','0973'),('0940','0972'),('0940','0973'),('0972','0973'),('Cascade','0940'),('Cascade','Dress'),('Middle','Dress'),('Turn','Dress'),('0953','Dress')]+[(aa,bb)for aa in ['0610','0727']for bb in ['0972','0973','Dress']]:
  q[a+'_'+b]=len(hits(tr[a],tr[b]))
 q['Facing_0972']=len(hits(tr['Facing'],tr['0972']))
 err={n:v for n,v in q.items()if n!='frame' and v}
 for n,l,r in [('0610','0611','0612'),('0727','0728','0729')]:
  at=[len(hits(tr[n],tr[k]))for k in ('0940',l,r)]
  q[n]=at
  if min(at)==0:err[n]=at
 if err:
  print('flag',f,err,flush=True);issues.append([f,err])
 q['zDress']=float(obj['Dress'][0][:,2].min());q['z0940']=float(obj['0940'][0][:,2].min());rows.append(q)

 tri=coords(clip,dg).astype('f')[srcface];sam=np.einsum('ijk,ij->ik',tri,weights)
 normals=k.unit(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]))
 cp,_,_=indexed(o['0940'],dg)
 q['edge1']=float(np.linalg.norm(cp[509]-cp[506]));q['edge2']=float(np.linalg.norm(cp[254]-cp[250]))
 vs=[];fs=[];off=0
 for u,ff in list(obj.values())+[geom(o[n],dg)for n in ('0012','0538','0009','0937') if not o[n].hide_render]+[geom(x,dg) for x in extras if not x.hide_render]:
  vs.append(u);fs.append(ff+off);off+=len(u)
 np.savez(place/f'{ij}.part.npz',p=np.vstack(vs).astype('f'),f=np.vstack(fs).astype('uint32'),pos=sam.astype('f'),n=normals.astype('f'))
 rec.write_text(json.dumps([q,err]));(place/f'{ij}.part.npz').replace(file)
 if len(rows)%30==0:print(ij,len(issues),round(time.monotonic()-start,2),flush=True)
(audit/f'D1sub{shard}.json').write_text(json.dumps(dict(rows=rows,issues=issues,sha=stamp)))
print(len(rows),len(issues),flush=True)
