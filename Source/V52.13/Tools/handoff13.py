from pathlib import Path
import numpy as np,hashlib,json
D=Path(__file__).resolve().parents[1];A=D/'Audit';M=D/'Mapping';U=D/'Temp'
def load(k):return json.loads((A/(k+'.json')).read_bytes())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(name,obj):(M/name).write_text(json.dumps(obj,ensure_ascii=False,indent=1),'utf8')
c=load('check13');b=load('build');h=load('fullhits')
assert c['sha256']==sha(D/'Blender'/c['target'])==h['source_sha256'] and h['exact'] and not c['materials']['unresolved_drivers']
data=dict(version='V52.13',source=c['source_sha256'],blend=c['sha256'],units='mm',geometry={},rig=dict(basis='V52.12 / T1',bones=156,identical_poses=171,extra='U1 F171 自然垂臂展示，独立于比较序列',fps=24,reference='V52.10/Tools/poses10.py'),scope=dict(M='U1制作网格及T1对照，拓扑及材质记录见Audit。',C='170帧骨骼与形态驱动测试，物理解算未运行。',R='本轮未导出游戏或网页模型，未切换运行端。'),invalid=['V49 / V50 / V50.1 接触面与缝合索引、XPBD、碰撞缓存','历史导出权重、法线与网格哈希、运行端分片、LOD及布料缓存','重排网格需重建三角面和重心坐标映射，未重算前不可套用旧解算'],next=['从U1变形后网格重导出，重建编辑端到游戏和网页端的拆分对应','更新缝线、保护区、接触代理与材质通道，逐帧重算后单独验收'])
for k in ('T1','U1'):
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
data['changed']=c['scenes']['U1']['diff']
mapping={}
for name,item in b['sleeve13'].items():
 first=data['geometry']['T1'][name]['vertices']; edges=item['midpoint_edges'];n=data['geometry']['U1'][name]['vertices']
 assert first==item['before'] and first+len(edges)==n and n==item['after']
 assert all(0<=a<first and 0<=b0<first for a,b0 in edges)
 mapping[name]=dict(preserved_slots=first,first_new=first,sources=edges)
for n,v in data['geometry']['U1'].items():
 if n not in mapping:assert data['geometry']['T1'][n]['vertices']==v['vertices']
write('index.json',dict(direction='U1 local indices (0-based). Original slots retained. For the two sleeves, newly inserted vertex first_new+i derives from sources[i] on the T1 sleeve. Shape fitting can change coordinates. Original UV corner and triangle indices must be rebuilt.',vertex=mapping,coat_edges=b['coat13']['diagonal']))
seams=load('seams11');assert sum(map(len,seams.values()))==282
write('seams13.json',dict(seams=seams,source_sha256=c['sha256'],preserve=['0943','0974'],peak_mm=max(c['scenes']['U1']['gap_mm']),protect={k:sorted(set(p[i]for lab,row in seams.items() for i,j in enumerate(lab.split('_'))if j==k for p in row)) for k in ['0937','0938','0939','0940','0943','0974']}))
data['seams']={'file':'seams13.json','strips':{k:data['geometry']['U1'][k]for k in ['0943','0974']}}
data['remap']='index.json'
write('handoff.json',data)
print('verified',len(rec),len(h['pairs']),[len(v['sources'])for v in mapping.values()])
