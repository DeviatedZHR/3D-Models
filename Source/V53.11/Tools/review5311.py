from pathlib import Path
import numpy as np,json,hashlib,base64
R=Path(__file__).resolve().parents[1];U=R/'Temp';A=R/'Audit';V=R/'Review'
def read(n):return json.loads((A/(n+'.json')).read_text('utf8'))
def enc(p):return base64.b64encode(p.read_bytes()).decode('ascii')
def compact(a):return json.dumps(a,ensure_ascii=False,separators=(',',':'))

versions=['Y0','Y1','Y2','Y3']
info={key:read(name)for key,name in dict(shape='shape5311',regional='regions5311',match='matched5311',cover='shoulderVisibilityFull',touch='shoulderTest',area='bodyArea').items()}
info['issues']={k:len(read(k)['issues'])for k in versions}
info['shorts']={k:read(k)['stats']['shortmax'][2] for k in versions}
info['rayStats']=[sum(row['total'][j]for row in info['cover']['poses'].values())for j in range(2)]
info['count']=read('cutsInfo')['section_count']
def pose(n):
 if n in ('D','X'):return np.load(R.parent/'V53.10/Temp'/('pose'+n+'.npz'))['joints']
 a=np.load(U/(n+'_bones.npz'))
 m=json.loads((R.parent/'V53.9/Audit/bones539.json').read_text('utf8'))
 return a['heads'][:,[a['names'].tolist().index(t)for t in m['names']]]
names=['脊柱','肋骨','上胸','颈','头']+[s+n for s in ('右','左')for n in ['锁骨','上臂','肘','腕','中指','髋','膝','踝','趾']]
joints={n:pose(n)for n in ['D',*versions,'X']}
dists={a+'_'+b:np.linalg.norm(joints[a]-joints[b],axis=2)for a,b in [('Y3','D'),('Y3','X'),('D','X'),('Y0','Y3'),('Y1','Y3'),('Y2','Y3')]}
info['track']=[[n,*['%.3f'%z[:,i].max()for z in list(dists.values())[:4]]]for i,n in enumerate(names)]
print('limbs',[(n,float(z[:,[10,11,12,19,20,21]].max())) for n,z in dists.items()])
(A/'tracks5311.json').write_text(compact(dict(names=names,unit='mm',frames=list(range(172)),distances={n:z.round(6).tolist()for n,z in dists.items()})),'utf8')
motion={k:json.loads((U/('j'+k+'.json')).read_text('utf8'))for k in joints}
assets={p.stem:enc(p) for p in V.glob('*.webp')}
for tag in versions:
 for key,ids in [('w',range(0,360,45)),('g',range(0,360,45)),('c',range(0,360,45)),('d',range(25)),('b',[0,13,37,85,130,140,150,160,163]),('h',range(144,171))]:
  for j in ids:assert tag+'-'+key+str(j) in assets
for tag in joints:
 for j in [0,1,13,25,37,85,120,130,140,150,160,163,171]:assert tag+'-s'+str(j)in assets
 for j in range(144,171):assert tag+'-k'+str(j)in assets
check=read("cutsInfo")
assert hashlib.sha256((R/'Blender'/check['master']).read_bytes()).hexdigest()==check['sha256']
assert not any(info['issues'].values())
(A/'reviewData5311.json').write_text(compact(info),'utf8')
for n in joints:
 assert len(motion[n])==172
 for f in range(172):assert n+'-m'+str(f)in assets
print('images',len(assets))
s=(R/'Tools/view5311.html').read_text('utf8')
for k,v in [('CUTJS',(R/'Tools/cuts5311.js').read_text('utf8')),('INFO',compact(info)),('MOTION',compact(motion)),('SECTIONS',(A/'cuts5311.json').read_text('utf8')),('PHOTOS',compact(assets))]:
 s=s.replace('@@'+k+'@@',v)
assert '@@' not in s and 'NaN,' not in s
(U/'model.html').write_text(s,'utf8')
print('bytes',len(s.encode('utf8')))
