"""Assemble full-rig diagnostic from rigextract.py and existing project PMX caches.
python -B V53.10/Tools/rig5310.py W2  (or X1).  No game animations."""
from pathlib import Path
import numpy as np, sys, json, hashlib
R=Path(__file__).resolve().parents[1];P=R.parent
sys.dont_write_bytecode=True
sys.path.insert(0,str(P/'V52.11/Tools'))
import refs11 as fk
tag=sys.argv[1] if len(sys.argv)>1 else 'W2'
F=R/'Temp'/('rig'+tag)
a=json.loads(F.with_suffix('.json').read_text('utf8'));w=dict(np.load(F.with_suffix('.npz')))
refs={k:dict(np.load(P/f'V52.9/Temp/ref/{k}.npz'))for k in 'DX'}
snap={k:dict(np.load(P/f'V53.3/Temp/refs{k}.npz'))for k in 'DX'}
assert a['source_sha']==str(refs['X']['sha'])
mp=a['mapping'];names=list(mp);sn=list(mp.values());frames=w['frames'].tolist()
def L(z):return np.linalg.norm(z,axis=-1)
def vangle(u,v):
 if L(u)*L(v)<.001:return None
 return deg(np.degrees(np.arctan2(L(np.cross(u,v)),u@v)))
def ang(a,b):
 m=np.swapaxes(a,-1,-2)@b
 return np.rad2deg(np.arctan2(np.linalg.norm(m-np.swapaxes(m,-1,-2),axis=(-1,-2))/np.sqrt(2),np.trace(m,axis1=-1,axis2=-2)-1))
def mm(x):return round(float(x),5)
def deg(x):return round(float(x),7)
def stats(x):return {n:mm(v)for n,v in zip(('mean','median','p95','peak'),[np.mean(x),*np.percentile(x,[50,95,100])])}
def profile(z):
 c=(z>1e-5).sum(1)
 return dict(vertices=len(z),empty=int((c==0).sum()),max_sum_error=deg(abs(z.sum(1)-1).max()),over4=int((c>4).sum()),influences=int(c.max()),pop=list(map(int,np.bincount(c))))
src=a['src'];dst=a['arm']
pmx={};q={};old={};fk.D=P/'V52.10/Temp';motion=dict(np.load(R/'Temp/poseAction.npz'))
for val in ['r','h','t','f']:motion[val]=motion[val][frames]
held=motion['f'].copy()
motion['f'][(held>130)&(held<171)]=150
for k,r in refs.items():
 n=r['n']=r['n'].tolist()
 same=set(src).intersection(n)
 def par(i):return n[r['parents'][i]] if r['parents'][i]>=0 else None
 vals=[dict(name=s,parent=par(i),head=r['loc'][i].round(4).tolist(),delta_mm=mm(L(r['loc'][i]-src[s]['head'])) if s in src else None,parent_match=src[s]['parent']==par(i) if s in src else None)for i,s in enumerate(n)]
 pmx[k]=dict(sha256=str(r['sha']),bones=len(n),common_names=len(same),parent_matches=sum(v['parent_match'] is True for v in vals),common_head=stats([v['delta_mm']for v in vals if v['name']in same]),skin=profile(r['ws'][r['part']==9]),all=profile(r['ws']),table=vals)
 camera=dict(np.load(R/'Temp'/('pose'+k+'.npz')));cam=snap[k];cam['v']=camera['v'][frames];cam['frames']=held;hist=[];err=[]
 assert np.array_equal(cam['frames'],frames)
 for j in range(len(cam['frames'])):
  v,joints,e=fk.retarget(r,motion,j)
  err.append(L(v-cam['v'][j]).max())
  hist.append(joints[[n.index(s[:-1]if s.endswith('D') else s)for s in sn]])
 assert max(err)<.002
 pmx[k]['same_action_max_mm']=deg(max(err));q[k]=np.array(hist);old[k]=list(range(len(frames)))
motion['f']=held
def cat(n):
 if 'Finger' in n:return '手指'
 if n.endswith(('L','R')):
  return dict(Shoulder='锁骨',UpperArm_1='肩',UpperArm_2='上臂扭转',Forearm_1='肘',Forearm_2='前臂扭转',Wrist='腕',Thigh_1='髋',Knee_1='膝',Foot='踝',Toes='前掌')[n[4:-2]]
 return dict(Root='根',Spine='脊柱',RibCage='胸廓',Chest='上胸',Neck='颈',Head='头')[n.replace('DEF-','')]
def parent(n):
 while n:
  n=dst[n]['parent']
  if n in mp:return n
def aa(d):return np.array(d['axis'])
def loc(n):return np.array(dst[n]['head'])
records=[]
for j,(n,s) in enumerate(mp.items()):
 u=parent(n);parentName=mp[u]if u else None
 row=dict(name=n,channel=s,label=cat(n),target_parent=dst[n]['parent'],source_parent=src[s]['parent'],source_fixed=src[s]['fixed'],source_local=src[s]['local'],comparable_parent=u,rest_basis_angle_deg=deg(ang(aa(dst[n]),aa(src[s]))),target_length_mm=mm(L(loc(n)-loc(u)))if u else None,
   drive_error_deg=deg(ang(w['rot'][:,j],w['drive'][:,j]).max()),probe=a['probe'][j])
 for k,r in refs.items():
  t=r['n'].index(s);d=r['loc'][t]
  e=L(q[k][:,j]-w['head'][old[k],j])
  obs=dict(bind_pivot_mm=mm(L(loc(n)-d)),pose_pivot_mm={str(f):mm(v) for f,v in zip(motion['f'],e)},peak_mm=mm(max(e)),peak_frame=int(motion['f'][np.argmax(e)]))
  if u:
   direction=d-r['loc'][r['n'].index(parentName)]
   obs.update(length_mm=mm(L(direction)),length_delta_mm=mm(row['target_length_mm']-L(direction)),axis_angle_deg=vangle(direction,loc(n)-loc(u)))
  row[k]=obs
 records.append(row)
grp=[]
for c in dict.fromkeys(r['label']for r in records):
 b=[r for r in records if r['label']==c]
 grp.append([c,len(b),*[max(r[k]['peak_mm']for r in b)for k in 'DX'],max(r['drive_error_deg']for r in b),deg(max(r['probe']['angle_error_deg']for r in b)),mm(min(r['probe']['skin_peak_mm']for r in b))])
print('joint',grp)
# Skin weights. Collapse half-twist and segmented bones to shared anatomical groups for comparison.
S=dict(np.load(P/'V53.4/Temp/result.npz'))
raw=dict(np.load(P/'V53.3/ProbeX/raw.npz'))
sel=np.flatnonzero(S['src']>=0);ii=S['src'][sel]
X=refs['X'];IX=np.flatnonzero(X['part']==9)[ii]
assert np.array_equal(raw['ws'][ii],X['ws'][IX]) and np.allclose(raw['q'][ii],S['p'][sel]) and np.array_equal(raw['bones'][ii],X['ids'][IX])
def canon(s):
 if s=='下半身':return '上半身'
 for a,b in [('手捩1','ひじ'),('手捩','ひじ'),('腕捩1','腕'),('腕捩','腕'),('足先EX','つま先')]:
  if s.endswith(a):return s[:1]+b
 return s
codes=list(dict.fromkeys(canon(s)for s in mp.values()))
def project(m,idx):
 weights=np.zeros((len(idx),len(codes)))
 parent=m['parents'];n=m['n']
 for j in range(4):
  a=m['ids'][idx,j];w=m['ws'][idx,j]
  for i in np.unique(a[w>0]):
   t=i
   while t>=0 and canon(n[t])not in codes:t=parent[t]
   if t>=0:
    selected=a==i;weights[selected,codes.index(canon(n[t]))]+=w[selected]
 return weights
def target():
 z=np.zeros((len(w['W']),len(codes)));u=z.copy()
 for g,v in zip(w['gn'],w['W'].T):
  if g in dst:
   b=g if g in mp else parent(g)
   if b:z[:,codes.index(canon(mp[b]))]+=v
  elif g in sn and g in src and src[g]['deform']:u[:,codes.index(canon(g))]+=v
 return z,u
def zones(p):
 x=np.abs(p[:,0]);y,z=p[:,1],p[:,2]
 # Spatial zones in target neutral frame; reference only for direct X donor comparison.
 return np.select([z>1386,x>411,x>370,x>286,(x>212)&(z>1050),(x>155)&(z>1050),(x>74)&(z>1290),z>1165,z>1040,z>825,z>640,z>505,z>215,z>95],['颈部','手部','腕','前臂','肘','上臂','肩峰','胸廓','腰腹','骨盆','大腿','膝','小腿','踝'],default='足部')
def summaries(z,which):
 out={}
 for n in dict.fromkeys(which):
  y=z[which==n]
  means=y.mean(0)
  out[n]=dict(count=len(y),dominant=[(codes[j],mm(means[j]))for j in np.argsort(-means) if means[j]>.01],influences=mm((y>1e-5).sum(1).mean()))
 return out
Xw=project(X,IX);z,u=target()
fullbody=zones(w['p'][0]);ys=fullbody[sel]
jointWeights={};targetWeights={};paired={}
for f in (0,37,130,150,160):
 mask=w['mask'][frames.index(f),0,:,None];eff=z*(1.-mask)+u*mask
 assert abs(eff.sum(1)-1).max()<.001
 tv=.5*np.abs(eff[sel]-Xw).sum(1)
 targetWeights[f]=summaries(eff,fullbody)
 paired[f]={n:stats(tv[ys==n])for n in dict.fromkeys(ys)}
 if f==0:jointWeights['body']=profile(w['W'][:,np.isin(w['gn'],list(dst))])
for k,r in refs.items():
 i=np.flatnonzero(r['part']==9)
 weights=project(r,i)
 jointWeights[k]=dict(skin=summaries(weights,zones(snap[k]['v'][0,i])),pct_geom_weights_above_four=mm(((r['ws']>1e-5).sum(1)>4).mean()*100))
# On common edges, compare strain changes rather than raw position deltas; different body sizes and poses are retained.
def edges(f):
 e=np.sort(np.c_[f.ravel(),np.roll(f,1,axis=1).ravel()],1)
 return np.unique(e,axis=0)
emap=np.full(len(S['src']),-1);emap[sel]=ii
targets=edges(S['f']);targets=targets[(emap[targets]>=0).all(1)]
Q=raw['G'];nslot=len(raw['q'])
source=edges(Q);code=source[:,0]*nslot+source[:,1];vs=np.sort(emap[targets],1)
targets=targets[np.isin(vs[:,0]*nslot+vs[:,1],code)]
vs=np.flatnonzero(X['part']==9)[emap[targets]]
def strains(v,e):return L(v[:,e[:,0]]-v[:,e[:,1]])
A=strains(w['p'][old['X']],targets);B=strains(snap['X']['v'],vs)
valid=(A[0]>.5)&(B[0]>.5)
ez=fullbody[targets]
strain=[]
for name in dict.fromkeys(ys):
 m=(ez==name).all(1)&valid
 if not m.any():continue
 ta,tb=[100*(v[1:,m]/v[0,m]-1)for v in [A,B]]
 strain.append([name,int((ys==name).sum()),int(sum(m)),mm(paired[0][name]['mean']*100),mm(paired[160][name]['mean']*100),mm(np.percentile(np.abs(ta),95)),mm(np.percentile(np.abs(tb),95)),mm(np.percentile(np.abs(ta-tb),95))])
print('strain',strain)
aux={n:dict(**v,primary_vertices_sum=mm(sum(t['weights'].get(n,0.)for t in a['parts'].values())))for n,v in dst.items()}
summary=dict(mapped=len(names),deform=len(dst),source=len(src),parts=len(a['parts']),vertices=sum(v['points']for v in a['parts'].values()),unweighted=sum(v['unweighted']for v in a['parts'].values()),over4=sum(v['over4']for v in a['parts'].values()),max_sum_error=deg(max(v['max_deviation']for v in a['parts'].values())),source_count=int(sum(bool(t['deform'])for t in src.values())),probe_max_deg=deg(max(t['angle_error_deg']for t in a['probe'])),restored_mm=mm(max(t['restore_mm']for t in a['probe'])),responsive=int(sum(t['skin_peak_mm']>.01 for t in a['probe'])),direct_donor_points=len(sel),common_edges=int(valid.sum()))
print('summary',summary)
out=dict(trial=tag,sha256=a['sha'],pmx=pmx,summary=summary,notes=[
'全表按骨名与功能映射。关节表使用同一组项目动作的 13 帧，两套独立参考用同一输入重算，顶点最大误差低于 0.002 mm。没有使用游戏原生动作。',
'关节中心位置差采用世界坐标，不对不同角色再做配准。根骨控制点与人体关节含义有别。局部坐标系夹角未补偿绑定姿态，驱动误差为实际目标旋转对已校准 RT537。独立驱动在 F171 对 56 条源骨分别增加 5°，记录目标旋转、完整人体几何响应与回零，不等于衣物碰撞测试。',
'权重覆盖所有受骨架控制的网格，>4 计基础权重超过 1e-5 的骨数大于四。双骨架的混合遮罩单独计算。女管理员缺失皮肤处不按零处理，不做跨拓扑逐点匹配。',
'分区按 F000 的空间范围近似归类。小刻权重仅匹配 V53.4 保留的原始皮肤顶点，合并扭转与分段至对应肢段、附属骨沿父链归类。权重差为平均总变差距离，0 表示相同，100 表示无相同组。形变按两模型都保留、初长均超过 0.5 mm 且同一区域的边，以 F000 为基准，汇总另 12 个姿态的相对边长变化绝对值，P95 表示 95 分位。'],
joint_header=['关节','通道','对管理员峰差 mm','对小刻峰差 mm','校准后峰误差 °','独立测试峰误差 °','各通道人体峰位移的最小值 mm'],joint=grp,
zone_header=['分区','原点','同源边','F000 权重差 %','F160 权重差 %',tag+' 形变 P95 %','小刻形变 P95 %','两者差值 P95 百分点'],zone=strain,
bones=records,all_source=src,all_target=aux,parts=a['parts'],profiles=jointWeights,target_zones=targetWeights,weight_tv=paired)
(R/'Audit'/('rig'+tag+'.json')).write_text(json.dumps(out,indent=1,ensure_ascii=False,allow_nan=False),'utf8')
