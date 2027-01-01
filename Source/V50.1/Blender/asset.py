from pathlib import Path
import sys,json
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent
V=D.parent
V50=V.parent/'V50'
sys.path.insert(0,str(V50/'Blender'))
from sew50 import *
from compose import install_actions
K=[937,938,939,940,943,946,947,974,975]
BN=[b['name'] for b in read(root/'Rig/rig156.json')]
cfg=read(root/'Rig/cloth50.json')
def mapper(k):
 return np.asarray(cfg['mapping'][str(k)],dtype=int) if str(k) in cfg['mapping'] else np.arange({974:43,975:1722}[k])
def additional(s,role,k):
 out=[part(s,role,k)]
 if role=='master' and k<974:
  out.append(bpy.data.objects[('50' if k==943 else '47')+' · 运行索引 · Game_%04d'%k])
 return out

def obj(s,role,k):
 if k==972:return s.objects['Game_0972' if role=='game' else skin]
 if k==973:return s.objects['Game_0973' if role=='game' else under]
 return part(s,role,k)
def coords(coll):
 t=np.empty((len(coll),3),'f')
 coll.foreach_get('co',t.ravel())
 return t
def evaluated(o):
 ob=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
 assert np.abs(np.array(ob.matrix_world)-np.eye(4)).max()<1e-5,ob.name
 return coords(ob.data.vertices)
def statics(s,role):return {k:evaluated(part(s,role,k))[mapper(k)]for k in K}
def checks(s,role):
 arr=statics(s,role)
 def loc(i):
  for k,(a,b) in cfg['ranges'].items():
   if a<=i<b:return int(k),i-a
  raise KeyError(i)
 g=read(root/'Model/Web/garments50.json')
 t={}
 def add(a,b):
  k,i=a;q,j=b
  t.setdefault('%04d-%04d'%(k,q),[]).append(float(np.linalg.norm(arr[k][i]-arr[q][j])*1e3))
 for i,j in g[0]['seamPairs']:add(loc(i),loc(j))
 for k,panel in enumerate(g,974):
  for i,j in enumerate(panel['anchors']):
   if j>=0:add((k,i),loc(j))
 return {k:dict(count=len(a),max_mm=max(a))for k,a in t.items()}
def setbase(o,sels,goals):
 m=o.data
 before=coords(m.vertices);d=goals-before[sels]
 if m.shape_keys:
  for sk in m.shape_keys.key_blocks:
   x=coords(sk.data);x[sels]+=d
   sk.data.foreach_set('co',x.ravel())
 before[sels]=goals
 m.vertices.foreach_set('co',before.ravel());m.update();o.update_tag()
def weightdict(o,idx):
 return {o.vertex_groups[g.group].name:float(g.weight)for g in o.data.vertices[idx].groups if g.weight>0 and o.vertex_groups[g.group].name in BN}
def setweights(o,idx,ws,available):
 # The native control rig has no Drape_* and Sleeve_* game-only bones.
 # Preserve their share as native weighted motion in the edited local group.
 existing=weightdict(o,idx)
 x={n:v for n,v in ws.items()if n in available}
 spill=sum(v for n,v in ws.items()if n not in available)
 if spill>1e-9:
  live={n:v for n,v in existing.items() if n in available}
  if not live:live=x.copy()
  assert live,(o.name,idx,ws)
  scale=spill/sum(live.values())
  for n,v in live.items():x[n]=x.get(n,0.)+v*scale
 total=sum(x.values());assert abs(total-1)<.00012,(o.name,idx,total)
 for n in existing.keys()-x.keys():o.vertex_groups[n].remove([int(idx)])
 for n,v in x.items():
  (o.vertex_groups.get(n) or o.vertex_groups.new(name=n)).add([int(idx)],v/total,'REPLACE')
 return spill
def merged(patch,k):
 suffix=str(k)
 ix=np.asarray(patch['id'+suffix],int)
 assert len(np.unique(ix))==len(ix)
 J=patch['J'+suffix];W=patch['W'+suffix]
 P=patch.get('P'+suffix)
 assert J.shape==W.shape==(len(ix),4)
 assert np.isfinite(W).all() and W.min()>-1e-7 and W.max()<1.0001
 assert P is None or (P.shape==(len(ix),3) and np.isfinite(P).all())
 by={}
 for j,key in enumerate(mapper(k)[ix]):
  wc={}
  for b,w in zip(J[j],W[j]):
   if w>0:wc[BN[int(b)]]=wc.get(BN[int(b)],0.)+float(w)
  if key in by:
   prv,w0=by[key]
   if P is not None:assert np.linalg.norm(P[prv]-P[j])<.000001,(k,key,'position mismatch',P[prv],P[j])
   assert max(abs(w0.get(n,0)-wc.get(n,0)) for n in set(w0)|set(wc))<5e-5,(k,key,'weight mismatch',w0,wc)
  else:by[key]=(j,wc)
 return np.array(list(by),int),[w for j,w in by.values()],P[[j for j,w in by.values()]] if P is not None else None

def build(role,test=False):
 source=models/(role+'.blend')
 patchfile=V/'patch.npz' if not test else D/'pilot.npz'
 patch=dict(np.load(patchfile))
 binding=read(motion/(role+'-bindings.json'))
 assert digest(source)==binding['model_sha256']
 s=load(source);s.frame_set(1)
 assert pose_signature(s)==read(rig/(role+'-skeleton.json')) and not node_tables()
 native=set(s.objects['RIG_FEMEND'].data.bones.keys()) if role=='master' else set(BN)
 stats=dict(role=role,source_sha256=digest(source),patch_sha256=digest(patchfile),map_source=digest(root/'Rig/cloth50.json'),edits={})
 goal={}
 for k in K:
  if 'id'+str(k) not in patch or not len(patch['id'+str(k)]):continue
  ii,W,P=merged(patch,k)
  obs=additional(s,role,k)
  old=coords(obs[-1].data.vertices)[ii]
  desired=old if P is None else P
  goal[k]=ii,desired
  for j,o in enumerate(obs):
   is_native=role=='master' and j==0 and k<974
   assert len(o.data.vertices)==max(mapper(k))+1
   spill=np.array([setweights(o,int(a),w,native if is_native else set(BN)) for a,w in zip(ii,W)])
   if P is not None:setbase(o,ii,coords(o.data.vertices)[ii]+(P-old) if is_native else P)
   o.data.update();o.update_tag()
   stats['edits'][o.name]=dict(count=len(ii),piece=k,shape_count=len(o.data.shape_keys.key_blocks) if o.data.shape_keys else 0,native_remap=int(np.sum(spill>0)),max_native_remap=float(spill.max()),rest_change_mm=float(np.max(np.linalg.norm(desired-old,axis=1))*1000))
 if role=='master':
  # Invert tiny differences of authored A-pose on the native body rig.
  for iteration in range(2):
   s.frame_set(1);bpy.context.view_layer.update()
   stack=[]
   for k,(ii,p) in goal.items():
    if k>=974:continue
    o=part(s,role,k);delta=p-evaluated(o)[ii]
    stack.append((o,ii,coords(o.data.vertices)[ii]+delta))
   for row in stack:setbase(*row)
 s.frame_set(1);bpy.context.view_layer.update()
 stats['before_save']=checks(s,role)
 stats['native_max_error_mm']={str(k):float(np.linalg.norm(evaluated(part(s,role,k))[ii]-p,axis=1).max()*1000)for k,(ii,p)in goal.items()}
 print('REST',role,stats['native_max_error_mm'],'gaps',max(a['max_mm']for a in stats['before_save'].values()),flush=True)
 if test:return
 s['GeneralMotion']='V50.1 / 第一阶段静态绑定候选。仅配套局部姿态包已重算，旧衣物缓存失效。'
 s['V49Mode']='EDIT / V50.1 / local garment binding trial'
 s['V501Patch']=stats['patch_sha256']
 txt=bpy.data.texts.new('00 · V50.1 衣物绑定候选')
 txt.write('V50.1 第一阶段。保留 156 骨接口与原动作，未加载历史接触位移包。\n本文件为独立静态候选。仅按局部帧包动态复核，旧衣物缓存失效。母版原生与运行参考的差异见派生记录。\n')
 dest=D/(role+'.blend')
 save(dest)
 s=load(dest);s.frame_set(1);bpy.context.view_layer.update()
 stats['reopened']=True;stats['sha256']=digest(dest)
 assert s['V501Patch']==stats['patch_sha256'] and pose_signature(s)==read(rig/(role+'-skeleton.json'))
 stats['reopen_seams']=checks(s,role);stats['rig_unchanged']=True
 stats['reopen_error']={}
 for k,(ii,p) in goal.items():
  ref=additional(s,role,k)[-1]
  idx,wset,_=merged(patch,k)
  err=0
  for i,w in zip(idx,wset):
   got=weightdict(ref,int(i))
   err=max(err,max(abs(w.get(n,0)-got.get(n,0))for n in set(w)|set(got)))
  stats['reopen_error'][str(k)]=dict(max_weight=err,max_position_mm=float(np.linalg.norm(coords(ref.data.vertices)[ii]-p,axis=1).max()*1000))
 assert max(q['max_mm']for q in stats['reopen_seams'].values())<=.2
 assert all(q['max_weight']<.00012 and q['max_position_mm']<.002 for q in stats['reopen_error'].values())
 write(D/(role+'-build.json'),stats)
 print('BUILT AND REOPENED',dest,stats['sha256'],flush=True)

if __name__=='__main__':
 for role in args()[1:]:build(role,args()[0]=='pilot')

