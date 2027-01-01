from pathlib import Path
import numpy as np,json,base64
R=Path(__file__).resolve().parents[1];A=R/'Audit';U=R/'Temp'
txt=lambda p:p.read_text('utf8')
read=lambda name:json.loads(txt(A/(name+'.json')))
as64=lambda p:base64.b64encode(p.read_bytes()).decode()
assets={q.stem:as64(q)for q in (R/'Review').glob('*.webp')}
for k in [12,14,0,21,11,2,18,9,16,17,6,1]:
 p=R.parent/'V53.8/Review'/('W1-d'+str(k)+'.webp')
 assets[p.stem]=as64(p)
assert len(assets)==306
d=read('pair539')['171'];rows=[]
for n,show in [('Dress','内搭'),('0940','蓝衣')]:
 for roi,r in [('front','前片'),('arch','胸前主弧'),('side','侧面'),('back','后片'),('neck','前领')]:
  a,b=[d[n+k][roi] for k in ('W1','W2')]
  if a[0]<5:continue
  rows.append([show+' · '+r,a[0]]+['%.2f'%x for x in [a[2],b[2],a[3],b[3]]])
names=['脊柱','肋骨','胸椎','颈','头']+[s+n for s in ('右','左')for n in ['肩','上臂','肘','腕','中指','髋','膝','踝','趾']]
joints={}
for f,q in read('bones539')['data'].items():
 if not q['ref']:continue
 d,x=q['ref']['D'],q['ref']['X']
 dd=np.linalg.norm(np.array(x['reference_joints'])-d['reference_joints'],axis=1)
 pts=[[n,*[round(m[i],3)for m in [x['original_delta_mm'],x['edited_delta_mm'],d['edited_delta_mm'],dd]]]for i,n in enumerate(names)]
 leg=[[l,*[round(a[k],3) for a in [q['original'],q['edited'],x['reference'],d['reference']]]]for k,l in zip(['hipZ','kneeZ','ankleZ','hip_minus_knee','thigh_length','shin_length','thigh_pitch','knee_flexion'],['髋高','膝高','踝高','髋膝高差','大腿长','小腿长','大腿下倾角','膝屈角'])]
 joints[f]=dict(pts=pts,leg=leg)
print(joints['160']['leg'],flush=True)
s=txt(R/'Tools/view539.html')
for key,val in [('TIB',read('knee539')['frames']['150']['corrected']['probes'][5]),('DATA',rows),('JOINT',joints),('SECTION',as64(A/'knee539.svg')),('PHOTOS',assets)]:
 s=s.replace('@@'+key+'@@',json.dumps(val,ensure_ascii=False,separators=(',',':')))
assert '@@' not in s
(U/'model.html').write_text(s,'utf8')
print(len(assets),len(s))
