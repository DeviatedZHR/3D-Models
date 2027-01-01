from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base541 import *
from b16 import *
from base541 import ROOT541,out,load541,src
home=ROOT541;temp=home/'Temp';audit=home/'Audit';review=home/'Review'
p16=out
def get16(tag='B1',source=False):
 s,o=load541(tag,out)
 return s,o,srcarm(s)

T7=temp;A7=audit; w=np.load((home.parent/'V53.16')/"Temp/D1.npy",mmap_mode="r")
import hashlib
if 'verify'in sys.argv:
 T7=temp/'disk';A7=T7;T7.mkdir(exist_ok=True)
def bones(arm,src):
 bns=list(arm.pose.bones)
 if src:
  bns=sorted([b for b in bns if 'pmx_index'in b.bone],key=lambda b:b.bone['pmx_index'])
  if len(bns)!=777:bns=list(arm.pose.bones)[:777]
 names=[b.name for b in bns]
 return bns,dict(heads=np.zeros((172,len(names),3),'f'),tails=np.zeros((172,len(names),3),'f'),names=np.array(names),parent=np.array([names.index(b.parent.name) if b.parent and b.parent.name in names else -1 for b in bns]))
def run(sc,label,oo,src=None,light=False):
 st=time.time();base=next(m.object for m in oo['0972'].modifiers if m.type=='ARMATURE')
 arms=[(a,*bones(a,j))for j,a in enumerate([base]+([src]if src else []))]
 extra=sorted(add_ons(sc,oo),key=lambda ob:2 if ob.get('waist13') else int(bool(ob.get('binding13'))));cut=0;sz=0;bs=0;bc=0;xv=[];xf=[]
 skin=oo['0972'].copy()
 for m in list(skin.modifiers):
  if m.type=='MASK':skin.modifiers.remove(m)
 sc.collection.objects.link(skin)
 if not light and label!='V0':out=np.lib.format.open_memmap(T7/(label+'.npy'),mode='w+',dtype='f',shape=w.shape)
 rows=[];gaps={};logs=[];crit=std+' 0972 0959 0960 0961 0963 0958 0954 0000'.split()
 mp={n:np.flatnonzero(k.lab==n)for n in k.ids}
 S=np.load(k.U/'shorts.npz');E=k.edges(S['f']);coat=[];CF=[];dresspts=[];dt=None
 idh=k.select(k.head);clipset=[0,13,25,37,85,118,120,130,140,150,160,163,171]
 cuffs={lab:[] for lab in ('0941','0942')}
 for f in [0,37,171]:
  activate(sc,f);dg=C.evaluated_depsgraph_get()
  if not light:
   for a,boneset,data in arms:
    M=np.array(a.matrix_world)
    for tag in ('head','tail'):
     data[tag+'s'][f]=(np.array([getattr(b,tag)[:]for b in boneset])@M[:3,:3].T+M[:3,3])*1000

  obj=parts(oo,dg,crit)
  r,tr,log=checks(obj,True)
  if extra:
   vv=[];ff=[];l=0
   for ex in extra:
    q,t=geom(ex,dg)
    if ex.get('waist13'):cut=l;sz=len(q)
    if ex.get('binding13'):bs=l;bc=len(q)
    vv.append(q);ff.append(t+l);l+=len(q)
   xv.append(np.vstack(vv));xf.append(np.vstack(ff))
  ca=geom(oo['Cascade'],dg);tc=tree(*ca);r.update(Cascade=len(selfcheck(tc,ca[1])),Cascade_0940=len(hits(tc,tr['0940'])),Cascade_Dress=len(hits(tc,tr['Dress'])))
  for part in ['Cascade','Cascade_0940','Cascade_Dress']:
   if r[part]:log.append([part,r[part]])
  for ls,rs in [('0940','0973'),('Middle','Dress'),('Turn','Dress'),('0953','Dress')]:
   ltree=tr[ls] if ls in tr else tree(*geom(oo[ls],dg))
   count=len(hits(ltree,tr[rs]));r[ls+'_'+rs]=count
   if count:log.append([ls+'_'+rs,count])
  if f in (0,37,130,150,160,171):
   report=calc(obj)
   (A7/(label+'_gap_'+str(f)+'.json')).write_text(json.dumps(report))
  if log:logs.append([f,log])
  if f in (0,171):gaps[str(f)]=metrics(tr)
  L=k.lens(np.diff(obj['0973'][0][E],axis=1)[:,0])
  if f==0:L0=L
  r.update(shortmax=float(np.max(L/L0)),p99=float(np.percentile(L/L0,99)))
  if not light and label!='V0':
   v=w[f].copy()
   for key0 in k.ids:
    if key0 in ('0972','0973'):continue
    if key0=='Dress':
     pts,tri=obj['Dress']
     if dt is not None:assert np.array_equal(dt,tri)
     dt=tri;dresspts.append(pts);continue
    o=oo[key0];a=obj[key0][0] if key0 in obj else coords(o,dg)
    if len(a)!=len(o.data.vertices):
     a,fr,_=indexed(o,dg)
    elif key0=='0940':fr=obj[key0][1]
    if key0=='0940':
     if len(a)>len(mp[key0]):
      coat.append(a.astype('f'));CF.append(fr.astype('i'))
      a=a[:len(mp[key0])]
    if key0 in cuffs:
     tmp,faces=geom(o,dg);cuffs[key0].append((tmp.astype('f'),faces.astype('i')));a=a[:len(mp[key0])]
    v[mp[key0]]=a
   v[pc:scut]=coords(skin,dg)
   v[scut:]=obj['0973'][0]
   out[f]=v
   r['head_diff']=float(k.lens(v[:pc][idh]-w[f,:pc][idh]).max())
   r['body_diff']=float(k.lens(v[pc:scut]-w[f,pc:scut]).max())
  rows.append(r)
  if log:print('issue',f,log,flush=True)
  if f%40==0:print('frame',label,f,len(logs),round(time.time()-st,1),flush=True)
 B.objects.remove(skin,do_unlink=True)
 if not light:
  bonekeys={'frames':np.arange(172)}
  for j,(a,boneset,data) in enumerate(arms):bonekeys.update({('src_'if j else '')+n:v for n,v in data.items()})
  np.savez(T7/(label+'_bones.npz'),**bonekeys)
  if label!='V0':out.flush()
  if coat:
   nf=max(map(len,CF));FF=np.zeros((172,nf,3),'i')
   for j,tri in enumerate(CF):FF[j,:len(tri)]=tri
   np.savez(T7/(label+'_coat.npz'),p=np.array(coat),f=FF)
 if dresspts:np.savez(T7/(label+'_dress.npz'),p=np.array(dresspts,'f'),f=dt)
 for key0,vals in cuffs.items():
  if vals:np.savez(T7/(label+'_'+key0+'.npz'),p=np.stack([r[0] for r in vals]),f=np.stack([r[1] for r in vals]))
 if xv:
  print('extra',label,[e.name for e in extra],bs,bc,cut,sz,flush=True)
  if label=='B1':assert sz>0 and bc==0
  np.savez(T7/(label+'_extra.npz'),p=np.array(xv,'f'),f=np.array(xf,'i'),binding_start=bs,binding_count=bc,waist_start=cut,waist_count=sz)
 stats={n:[sum(x[n]>0 for x in rows),sum(x[n] for x in rows),max(x[n] for x in rows),int(np.argmax([x[n]for x in rows]))]for n in rows[0]}
 print('status',label,{n:v for n,v in stats.items()if v[1]},flush=True)
 info=dict(variant=label,frames=rows,stats=stats,issues=logs,gaps=gaps,frame_ids=list(range(172)),control_points=len(oo['0940'].data.vertices)-2530)
 (A7/(label+('_test' if light else '')+'.json')).write_text(json.dumps(info,ensure_ascii=False),'utf8')
T7=temp/'checkTail';T7.mkdir(exist_ok=True);A7=T7
if __name__=='__main__':
 opts=sys.argv[sys.argv.index('--')+1:]
 if 'disk' in opts:
  path=p16;bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False)
 for label in [a for a in opts if a in ('A1','B1')]:
  if 'disk' in opts:
   sc=next(s for s in B.scenes if s.get('trial')==label);activate(sc,0);oo=ids(sc)
   import cuff541,thigh541,cloth541cuff
   cuff541.apply(sc,oo);thigh541.apply(sc,oo);C.view_layer.update()
   src=next((a for a in sc.objects if a.type=='ARMATURE' and len(a.data.bones)>700),None)
  else:
   sc,oo,src=get16(label,True)
  run(sc,label,oo,src,'light'in opts)
