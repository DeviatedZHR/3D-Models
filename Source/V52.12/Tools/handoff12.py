from pathlib import Path
import numpy as np,hashlib,json
D=Path(__file__).resolve().parents[1];A=D/'Audit';M=D/'Mapping';U=D/'Temp'
def load(k):return json.loads((A/(k+'.json')).read_bytes())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(name,obj):(M/name).write_text(json.dumps(obj,ensure_ascii=False,indent=1),'utf8')
c=load('check12');b=load('build');h=load('fullhits')
assert c['sha256']==sha(D/'Blender'/c['target'])==h['source_sha256'] and h['exact'] and not c['materials']['unresolved_drivers']
data=dict(version='V52.12',source=c['source_sha256'],blend=c['sha256'],units='mm',geometry={},rig=dict(basis='V52.11 / B3',bones=156,identical_poses=171,fps=24,reference='V52.10/Tools/poses10.py'),scope=dict(M='T1制作网格及B3对照，拓扑及材质记录见Audit。',C='170帧确定性姿态抽测，物理解算未运行。',R='本轮未导出游戏或网页模型，未切换运行端。'),invalid=['V49 / V50 / V50.1 接触面与缝合索引、XPBD、碰撞缓存','历史导出权重、法线与网格哈希、运行端分片、LOD及布料缓存','重排网格需重建三角面和重心坐标映射，未重算前不可套用旧解算'],next=['从T1变形后网格重导出，重建编辑端到游戏和网页端的拆分对应','更新缝线、保护区、接触代理与材质通道，逐帧重算后单独验收'])
for k in ('B3','T1'):
 d=dict(np.load(U/(k+'.npz')))
 frames=json.loads((U/f'film{k}.source.json').read_bytes());assert frames['matched_all_frames']
 ranges=load('joints')[k]['parts'];rec={}
 for name,row in ranges.items():
  first,n,ts,hidden=row
  idx=d['ids'][d['part']]==name
  assert np.count_nonzero(idx)==n
  f=d['f'][idx[d['f'][:,0]]]-first;e=d['edge'][idx[d['edge'][:,0]]]-first
  rec[name]=dict(start=first,vertices=n,triangles=ts,hidden=hidden,rest_sha256=hashlib.sha256(d['v'][0,idx].tobytes()).hexdigest(),triangles_F0=hashlib.sha256(f.tobytes()).hexdigest(),edges=hashlib.sha256(e.tobytes()).hexdigest())
 data['geometry'][k]=rec
data['changed']=c['scenes']['T1']['diff']
mapping={'0972':json.loads((M/'body.json').read_bytes())}
for n in ('Cascade','Middle','Turn'):mapping[n]=b['skirt12'][n]['index_from']
for n,v in mapping.items():
 before=data['geometry']['B3'][n]['vertices'];after=data['geometry']['T1'][n]['vertices']
 assert len(v)==after and len(set(v))==len(v) and min(v)>=0 and max(v)<before
for n,v in data['geometry']['T1'].items():
 if n not in mapping:assert data['geometry']['B3'][n]['vertices']==v['vertices']
write('index.json',dict(direction='T1 local vertex to B3 local source. Other meshes retain vertex slots. Triangle indices are not interchangeable.',vertex=mapping))
seams=load('seams11');assert sum(map(len,seams.values()))==282
write('seams12.json',dict(seams=seams,source_sha256=c['sha256'],preserve=['0943','0974'],peak_mm=max(c['scenes']['T1']['gap_mm']),protect={k:sorted(set(p[i]for lab,row in seams.items() for i,j in enumerate(lab.split('_'))if j==k for p in row)) for k in ['0937','0938','0939','0940','0943','0974']}))
data['seams']={'file':'seams12.json','strips':{k:data['geometry']['T1'][k]for k in ['0943','0974']}}
data['remap']='index.json'
write('handoff.json',data)
print('verified',len(rec),len(h['pairs']),[len(v)for v in mapping.values()])
