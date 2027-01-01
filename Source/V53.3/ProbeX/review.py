from pathlib import Path
import numpy as np,json,sys
R=Path(__file__).resolve().parent;V=R.parent
sys.path.insert(0,str(V/'Tools'))
import raster533 as r
r.R=R
a=np.load(R/'raw.npz');g=np.load(R/'fit.npz');T=np.load(R/'X2.npy')
s=r.load('S1');p=s['v'][0]
views=[
('锁骨与肩峰',0,291,(0,0,1325)),
('肩部斜前',38,274,(103,-20,1320)),
('肩胛与后颈',180,312,(0,0,1314)),
('上臂和肘窝',0,346,(220,0,1228)),
('前臂背侧',179,297,(296,0,1131)),
('指节与掌部',52,181,(448,-3,938)),
('胸廓与侧腹',25,443,(0,0,1197)),
('腰背',180,379,(0,0,1157)),
('膝盖与大腿',0,395,(0,0,680)),
('小腿后侧',179,337,(0,0,483)),
('同衣试穿',0,637,(0,-5,1206)),
('裸露区域总览',0,1190,(0,0,891))]
pack=[('S1',g['v'],g['f']),('X1',a['q'],a['G']),('X2',T,a['G']),('X3',g['new'],g['f'])]
for k,v,f in pack[-1:]:
 for j,(name,theta,sz,ctr) in enumerate(views):
  v0=v;f0=f
  if j in [3,4,5]:f0=f[v[f,0].mean(1)>157]
  cols=None
  if j==10:
   sel=['Dress','0937','0938','0939','0940','0943','0941','0942','0974']
   t=r.filt(s,sel)
   cols=np.empty((len(v)+len(p),3),'f');cols[:len(v)]=[235,189,165];cols[len(v):]=[65,87,147];cols[len(v):][s['labels']=='Dress']=[234,236,244]
   v0=np.vstack([v,p]);f0=np.vstack([f,t+len(v)])
  for wire in ([False,True] if j!=10 else [False]):
   im=r.render(v0.astype('f'),f0.astype('i'),theta,sz,736,591,ctr,'wire' if wire else 'clay',cols=cols,aa=2)
   r.save(im,k+('w' if wire else 'v')+str(j),95)
  print(k,j,flush=True)
(R/'view.json').write_text(json.dumps(views,ensure_ascii=False),'utf-8')
