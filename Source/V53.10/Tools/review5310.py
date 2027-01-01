from pathlib import Path
import numpy as np,json,hashlib,base64
R=Path(__file__).resolve().parents[1];U=R/'Temp';A=R/'Audit';V=R/'Review'
def read(n):return json.loads((A/(n+'.json')).read_text('utf8'))
def enc(p):return base64.b64encode(p.read_bytes()).decode('ascii')
def compact(a):return json.dumps(a,ensure_ascii=False,separators=(',',':'))
info={'regional':read('regions5310')}
versions=['W2','X1']
labels={'Dress':'内搭','0940':'外衣'}
regions={'front':'前片','arch':'胸前主弧','side':'侧面','back':'后片','neck':'前领'}
fit=read('pair5310')
info['fit']={i:[['%.2f'%fit['171']['0940'+i][k][2],s+' · mm']for k,s in zip(['arch','front','back'],['蓝衣胸前主弧','蓝衣前片','蓝衣后片'])]for i in versions}
info['inner']={i:[['%.2f'%fit['171']['Dress'+i][k][2],s+' · mm']for k,s in zip(['arch','front','side'],['内搭胸前主弧','内搭前片','内搭侧面'])]for i in versions}
info['gaps']={}
for f,t in fit.items():
 if f=='sha':continue
 lines=[]
 for n,title in labels.items():
  for k,r in regions.items():
   a,b=[t[n+v][k]for v in versions]
   if a[0]<5:continue
   lines.append([title+' · '+r,a[0]]+['%.2f'%u for u in (b[2],a[2],b[3],a[3])])
 info['gaps'][f]=lines
info['rays']=[sum(r[-1] for r in read('visibility'+v)) for v in versions]
info['knee']={};info['km']={}
for f in ['150','160']:
 t=read('kneeFinal5310')['frames'][f]
 rows={}
 for v in [*versions,'X']:
  g=t[v];rows[v]=[['%.2f'%g['probes'][2],'股骨后侧 · mm'],['%.2f'%g['probes'][5],'胫骨后侧 · mm'],['%.2f'%g.get('rms_mm',0),'左膝误差 · mm']]
 info['knee'][f]=rows
 km=[[label,*[rows[v][j][0]for v in rows]]for j,label in enumerate(['股骨后侧','胫骨后侧','233 点 RMS'])]
 for k,label in [('patella_mm','膝前测点'),('med_mm','点距中位数'),('p95_mm','点距 P95'),('max_mm','点距最大值')]:
  km.append([label,*[('%.2f'%t[v][k] if k in t[v]else '—')for v in rows]])
 km.insert(2,['膝窝斜向深度',*['%.2f'%t[v]['probes'][0] for v in rows]])
 info['km'][f]=km
a,b=[read('rig'+v) for v in versions]
info['rig']=dict(summary=b['summary'],joint=b['joint'])
info['ctrl']=[[r['label'],r['channel'],r['name'],'%.2f'%l['probe']['skin_peak_mm'],'%.2f'%r['probe']['skin_peak_mm'],'%.6f'%r['probe']['angle_error_deg'],'%.4f'%r['probe']['restore_mm']]for l,r in zip(a['bones'],b['bones'])]
info['zone']=[[r[0],r[2],*['%.2f'%v for v in (r[4],l[4],r[5],l[5],r[6])]]for l,r in zip(a['zone'],b['zone'])]
info['over']=[[k,q['points'],q['over4']]for k,q in b['parts'].items()if q['over4']]
info['stats']=[[n,*[u['summary'][k] for u in (a,b)]]for n,k in [('小刻源骨','source'),('目标骨','deform'),('人体映射通道','mapped'),('独立转动带动皮肤','responsive'),('蒙皮部件','parts'),('控制顶点','vertices'),('零权重','unweighted'),('基础权重超过四影响','over4'),('小刻同源点','direct_donor_points'),('同源有效边','common_edges')]]
q=read('probe5310')['trials']['X1']['summary'];issues=read('X1')['issues']
info['bound']='X1 在 172 帧中检查 8 项自交与 23 组部件相交，发现问题的帧数为 %d。另有 %d 组独立输入检出相交。检查未穷举全部部件和子帧。鞋面、鞋底和袜口本来有重叠，独立前掌试验检查的是新增相交。'%(len(issues),q['distinct_inputs_with_hits'])
def pose(n):
 if n in ('D','X'):return np.load(U/('pose'+n+'.npz'))['joints']
 a=np.load((U if n=='X1'else R.parent/'V53.9/Temp')/(n+'_bones.npz'))
 m=json.loads((R.parent/'V53.9/Audit/bones539.json').read_text('utf8'))
 return a['heads'][:,[a['names'].tolist().index(t)for t in m['names']]]
names=['脊柱','肋骨','上胸','颈','头']+[s+n for s in ('右','左')for n in ['锁骨','上臂','肘','腕','中指','髋','膝','踝','趾']]
joints={n:pose(n)for n in ('D','W2','X1','X')}
dists={a+'_'+b:np.linalg.norm(joints[a]-joints[b],axis=2)for a,b in [('X1','D'),('X1','X'),('D','X'),('W2','X1')]}
info['track']=[[n,*['%.3f'%z[:,i].max()for z in list(dists.values())[:3]]]for i,n in enumerate(names)]
print('limbs',[(n,float(z[:,[10,11,12,19,20,21]].max())) for n,z in dists.items()])
(A/'tracks5310.json').write_text(compact(dict(names=names,unit='mm',frames=list(range(172)),distances={n:z.round(6).tolist()for n,z in dists.items()})),'utf8')
motion={k:json.loads((U/('j'+k+'.json')).read_text('utf8'))for k in joints}
assets={p.stem:enc(p) for p in V.glob('*.webp')}
assert len(assets)==908,len(assets)
for n in joints:
 assert len(motion[n])==172
 for f in range(172):assert n+'-m'+str(f)in assets
print('images',len(assets))
s=(R/'Tools/view5310.html').read_text('utf8')
for k,v in [('CUTJS',(R/'Tools/cuts5310.js').read_text('utf8')),('INFO',compact(info)),('MOTION',compact(motion)),('SECTIONS',(A/'cuts5310.json').read_text('utf8')),('PHOTOS',compact(assets))]:
 s=s.replace('@@'+k+'@@',v)
assert '@@' not in s and 'NaN,' not in s
(U/'model.html').write_text(s,'utf8')
print('bytes',len(s.encode('utf8')))
