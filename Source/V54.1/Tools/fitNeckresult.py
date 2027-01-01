import json,numpy as np
from pathlib import Path
T=Path('Temp');S=Path('Audit')
z=np.load(T/'fitNeckFormalData.npz')
d=json.loads((T/'fitNeckReadback.json').read_text(encoding='utf8'))
d['scope']=d['scope'].replace('F130 leaning','F130 arms crossed')
assert d['hash'].startswith('970a598f')
paths=[[(88,852),(88,90),(87,90),(87,91),(89,91),(89,93),(92,93),(92,95),(95,97),(97,159),(159,163),(163,164),(164,166),(166,168),(168,172),(171,172),(171,176),(171,180)],
 [(246,250),(246,251),(247,251),(247,252),(247,254),(254,359),(254,356),(286,356),(286,354),(288,354),(288,353),(350,353),(350,352),(349,352),(349,351),(345,351)],
 [(134,136),(134,140),(139,140),(139,144),(143,144),(143,148),(143,147),(137,147),(141,147),(145,147),(145,150),(149,150),(149,158),(158,833),(833,834),(834,836),(836,843),(843,844)],
 [(231,241),(231,239),(231,238),(231,233),(224,233),(224,232),(230,232),(228,232),(228,235),(234,235),(234,363),(363,365),(365,366),(366,369),(369,372),(372,373)]]

tracks=[[129,132,139,144,167,168],[133,137,143,148,156,164],[138,141,147,152,154,159],[142,145,150,153,155,95],[146,149,158,157,160,93],[151,833,834,161,162,91],[219,218,221,231,239],[220,222,224,233,238,240],[223,225,230,232,237,360],[227,226,228,235,361,358],[229,234,363,362,357,354],[236,365,366,364,355,352]]
rims=[[126,129,133,138,142,146,151,839,842],[216,219,220,223,227,226,229,236,368,371]]
def norm(a):return np.linalg.norm(a,axis=-1)
def arc(a):return norm(np.diff(a,axis=0)).sum().item()
def measure(p,which):
 m=[arc(p[t]) for t in tracks];arcs=[arc(p[t]) for t in rims];chords=[norm(p[t[0]]-p[t[-1]]).item() for t in rims]
 return {'rolled_path_length_mm':m,'rolled_path_length_median_mm':float(np.median(m)),'rolled_chord_median_mm':float(np.median([norm(p[t[0]]-p[t[-1]]) for t in tracks])),'opening_arcs_mm':arcs,'opening_chords_mm':chords,'arc_chord_ratio':np.divide(arcs,chords).tolist()}
def stripe(p,x):
 out=[]
 for path in paths:
  i,j=np.array(path).T
  u=(3.65-x[i])/(x[j]-x[i]); assert u.min()>=0 and u.max()<=1, (u.min(),u.max())
  line=p[i]+u[:,None]*(p[j]-p[i])
  D=np.diff(line,axis=0);D/=norm(D)[:,None];ang=np.degrees(np.arccos(np.clip((D[1:]*D[:-1]).sum(1),-1,1)))
  out.append({'max_deg':ang.max().item(),'p95_deg':float(np.percentile(ang,95)),'turns_deg':ang.tolist()})
 return out
d['shape_method']={'scope':'F171, millimeters, twelve matched fixed mesh paths across the inner roll, not total pattern width. Arcs use matching original mesh edges along left/right opening. Chords are 3D endpoint distances.','paths':tracks,'rims':rims}
d['highlight_method']={'scope':'F171, two main and two smaller secondary ridges, ordered. 3-D turning angles of V523_Roll.x=3.65 ridge samples. This is an attribute-line proxy, not a brightness measurement. F_without_fitSheen isolates the shader change using current geometry and previous attributes.','intersected_edges':paths}
for k in ['previous','current','A1']:
 p=z[k+'171'].astype(float);x=z[k+'x'].astype(float)
 edges=set(tuple(sorted(y)) for t in z[k+'f'] for y in zip(t,np.roll(t,1)))
 for t in tracks+rims:
  for e in zip(t,t[1:]): assert tuple(sorted(e)) in edges, (k,e)
 m=d['data'][k]['shape']=measure(p,k)
 print(k,m['rolled_path_length_median_mm'],m['rolled_chord_median_mm'],m['opening_arcs_mm'],m['arc_chord_ratio'])
 print([np.round(d['data'][k][i]['median'],2).tolist() for i in ('F171','F037','F130')])
 if k!='A1':
  h=d['data'][k]['highlight']=stripe(p,x)
  print(k,[round(a['max_deg'],2) for a in h])
d['F_without_fitSheen']=stripe(z['current171'].astype(float),z['previousx'].astype(float))
print('F',[round(a['max_deg'],2) for a in d['F_without_fitSheen']])
(S/'fitNeck.json').write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf8')

