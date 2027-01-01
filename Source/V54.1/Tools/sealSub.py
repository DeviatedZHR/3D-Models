from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base541 import *
from b16 import *
from base541 import ROOT541,out,load541,src
home=ROOT541;temp=home/'Temp';audit=home/'Audit';review=home/'Review'
from sealFinish import candidate
out=p16=candidate
audit=home/'Temp'/'sealed'
audit.mkdir(exist_ok=True)
def get16(tag='B1',source=False):
 s,o=load541(tag,out)
 return s,o,srcarm(s)

label='B1'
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
folds=np.load(home/'Tools/cuff541.npz')
mask=np.zeros(1066,bool);mask[np.load(home/'Tools/wireFinish.npz')['pick']]=True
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
 q={'frame':f};measured={}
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
 for n in ('0943','0938','0939','0955','0956'):
  p,t=geom(o[n],dg)
  if n in ('0955','0956'):
   lo,hi=(0,453) if n=='0955' else (238,695)
   t=t[(t.min(1)>=lo)&(t.max(1)<hi)]
  b=tree(p,t);z=selfcheck(b,t)
  if len(z):
   l,h=t[z[:,0]],t[z[:,1]];z=z[np.linalg.norm(p[l[:,:,None]]-p[h[:,None,:]],axis=3).min((1,2))>.0005]
  q[n+'_self']=len(z)
  if n not in ['0955','0956']:q[n+'_skin']=len(hits(b,tr['0972']))
 for n,cuff,lo,hi in [('0955','0941',0,453),('0956','0942',238,695)]:
  v,t=geom(o[n],dg);t=t[(t.min(1)>=lo)&(t.max(1)<hi)]
  q[n+'_cuff']=len(hits(tree(v,t),tree(*geom(o[cuff],dg))))
 for cuff,blue,white in [('0941','0938','0935'),('0942','0939','0936')]:
  p,t=geom(o[cuff],dg);v,u=geom(o[blue],dg);b=tree(p,t)
  anchor=folds[cuff+'J']
  mm=float(np.linalg.norm(p[375:396]-v[anchor],axis=1).max())
  measured[cuff+'_gap_mm']=mm
  q[cuff+'_edge']=int(mm>.0005)
  z=selfcheck(b,t)
  if len(z):
   l,h=t[z[:,0]],t[z[:,1]];z=z[np.linalg.norm(p[l[:,:,None]]-p[h[:,None,:]],axis=3).min((1,2))>.0005]
  q[cuff+'_self']=len(z)
  z=np.asarray(hits(b,tree(v,u)),dtype=int).reshape(-1,2)
  if len(z):
   l,h=t[z[:,0]],u[z[:,1]];z=z[np.linalg.norm(p[l[:,:,None]]-v[h[:,None,:]],axis=3).min((1,2))>.0005]
  q[cuff+'_blue']=len(z)
  whiteBV=tree(*geom(o[white],dg))
  q[cuff+'_white']=len(hits(b,whiteBV))
  q[blue+'_white']=len(hits(tree(v,u),whiteBV))
  q[cuff+'_skin']=len(hits(b,tr['0972']))
 roll=geom(o['0937'],dg);rollBV=tree(*roll)
 for kk in ('Facing','Dress','0972','0940'):q['lapel_'+kk]=len(hits(rollBV,tr[kk]))
 q['lapel_self']=len(selfcheck(rollBV,roll[1]))
 import hood541
 seam,st=geom(o['0943'],dg);st=st[199:]
 gen=tree(seam,st)
 assert len(st)==10 and len(seam)==216
 gap=np.vstack([seam[[33,208,209,210,211,212,63]]-obj['0940'][0][[15,*hood541.B,985]],seam[[32,213,214,215,62]]-roll[0][[559,*hood541.U,450]]])
 mm=float(np.linalg.norm(gap,axis=1).max());measured['hood_gap_mm']=mm;q['hood_seam']=int(mm>.0005)
 q['hood_dress']=len(hits(gen,tr['Dress']))
 for key,other,tree2 in [('0940',obj['0940'],tr['0940']),('0937',roll,rollBV)]:
  v,tt=other;z=np.asarray(hits(gen,tree2),dtype=int).reshape(-1,2)
  if len(z):
   x,y=st[z[:,0]],tt[z[:,1]];z=z[np.linalg.norm(seam[x[:,:,None]]-v[y[:,None,:]],axis=3).min((1,2))>.0005]
  q['hood_'+key]=len(z)
 for key in ('0845','0846','0847'):
  q['ring_'+key]=len(hits(tree(*geom(o[key],dg)),tr['0972']))
 hair,ht=geom(o['0538'],dg);h=tree(hair,ht)
 for key in ['0937','0938','0939','0940','0943','0972','Dress']:
  q['hair_'+key]=len(hits(h,tree(*geom(o[key],dg))))
 w,wt=geom(o['0956'],dg);bar=tree(w,wt[mask[wt].all(1)])
 for k2 in ['0942','0939','0936','0972']:
  q['bar_'+k2]=len(hits(bar,tree(*geom(o[k2],dg))))
 q['bar_star']=len(hits(bar,tree(w,wt[~mask[wt].any(1)])))
 tie='0948 0949 0950 Metal Seat Pin'.split()
 trg={k2:tree(*geom(o[k2],dg))for k2 in tie}
 for no,key in enumerate(tie[:3]):
  for name in tie[no+1:]+['0972','0940','Dress']:
   q[key+'__'+name]=len(hits(trg[key],trg[name] if name in trg else tr[name]))
 err={n:v for n,v in q.items()if n!='frame' and v}
 for n,l,r in [('0610','0611','0612'),('0727','0728','0729')]:
  at=[len(hits(tr[n],tr[k]))for k in ('0940',l,r)]
  q[n]=at
  if min(at)==0:err[n]=at
 q.update(measured)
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
(audit/f'B1sub{shard}.json').write_text(json.dumps(dict(rows=rows,issues=issues,sha=stamp)))
print(len(rows),len(issues),flush=True)