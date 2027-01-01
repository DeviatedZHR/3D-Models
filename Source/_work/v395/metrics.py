from pathlib import Path
import numpy as np,json,csv,itertools
p=Path(__file__).resolve().parent
def rd(z):return json.loads((p/(z+'.json')).read_text('utf8'))
D={z:rd('audit'+('A' if z=='D' else z)) for z in 'BCD'};L=min(len(d['frames'])for d in D.values())
T=np.arange(701,701+L);S={'master':[701,700+L],'stance':[1102,1246],**rd('spans')}
arr=lambda z,n: np.array([D[z]['frames'][str(f)][n] for f in T])
J={z:arr(z,'j') for z in D}
def mag(x):return np.linalg.norm(x,axis=-1)
def slope(x):
 a=x[:,21]-x[:,19];return np.degrees(np.arctan2(mag(a[:,:2]),a[:,2]))
def shoe(x):
 p0=x[:-1];p1=x[1:];q=np.abs(p0[:,:,2])<=3;q&=np.abs(p1[:,:,2])<=3
 k=[i for i in range(len(q)) if q[i].any() and mag(np.ptp(p0[i,q[i],:2],axis=0))>=90]
 d=np.array([np.median(mag((p0[i,q[i]]-p1[i,q[i]])[:,:2])) for i in k])
 return [x[:,:,2].min(),len(d),np.mean(d)if len(d)else None,d.max()if len(d)else None]
def pairs(left,right):return [str(i)+'-'+str(j) for i in left for j in right]
groups={'faces':pairs([22],[0,1,2,3,11,14,15]),'hair':pairs([21],[0,1,2,3,11,14,15]),'hairInner':pairs([21],[23,24,25]),'cuff':pairs([0,1],[4,5,6,7]),'sleeve':pairs([2,3],[4,5,6,7]),'hands':pairs([14,15],[4,5,6,7]),'clasp':['14-15'],'scarf':pairs([0,1,14,15],[10,12,13]),'skirt':pairs([16,17,18,19],[4,5,6,7]),'lining':['8-2','9-3'],'seat':pairs([4,5,6,7,16,17],[20])}
def stat(samples,names,start):
 counts=[sum(r['pairs'].get(k,0)for k in names)for r in samples]
 hits=sum(i>0 for i in counts)
 depth=[max((r['contact_depth_mm'].get(k,0) for k in names),default=0)for r in samples]
 streak=max((len(list(q))for on,q in itertools.groupby(counts,key=bool) if on),default=0)
 return [hits,sum(counts),max(depth)if max(depth)>0 else None,start+int(np.argmax(depth))if max(depth)>0 else None,streak]
data={};series={}
for name,(lo,hi) in S.items():
 if hi>700+L:continue
 data[name]={}
 for z in D:
  t=slice(lo-701,hi-700);j=J[z][t];base=J['B'][t];q=mag(j-base)
  d=[D[z]['frames'][str(f)]for f in T[t]];lap=np.array([a['lapgap'] for a in d if len(a['lapgap'])])
  m=dict(chest=slope(j).max(),wrist_sep=np.abs(j[:,0,0]-j[:,1,0]).mean(),wrist_ht=(j[:,0,2]-j[:,4,2]).max(),wrist_top=j[:,0,2].max(),hip=np.ptp(j[:,18,2]),wrist_arc=mag(np.diff(j[:,0],axis=0)).sum(),seam=max(a['seam'] for a in d),hardware=np.array([a['rigid'] for a in d]).max(),lap=np.median(lap,axis=0).tolist()if lap.size else None)
  for label,i,k in [('wrist',0,2),('shoulder',4,6),('elbow',6,8),('pelvis',18,19)]:
   dv=q[:,i:k];vel=mag(np.diff((j-base)[:,i:k],axis=0));m[label]=[dv.mean(),np.percentile(dv,95),dv.max(),vel.mean(),mag(np.diff(j[:,i:k],axis=0)).max()]
  m['contact']={k:stat(d,g,lo) for k,g in groups.items()}
  a=p/('ground'+('A' if z=='D' else z)+'.npz')
  if a.exists():
   g=np.load(a)
   if len(g['L'])>=hi-700:m['feet']=[shoe(g[h][t])for h in 'LR']
  data[name][z]=m
for z in D:
 j=J[z];d=[D[z]['frames'][str(f)]for f in T]
 series[z]=np.array([np.abs(j[:,0,0]-j[:,1,0]),j[:,0,2]-j[:,4,2],slope(j),j[:,18,2],mag(j[:,0]-J['B'][:,0]),mag(j[:,4]-J['B'][:,4]),mag(j[:,6]-J['B'][:,6]),[max(r['contact_depth_mm'].values(),default=0) for r in d],[sum(r['pairs'].get(k,0) for k in groups['cuff']+groups['sleeve'])for r in d],[sum(r['pairs'].get(k,0)for k in groups['hands'])for r in d]]).round(3).tolist()
with (p/'perframe.csv').open('w',encoding='utf-8-sig',newline='') as fp:
 w=csv.writer(fp);w.writerow(['frame','version']+[label+'.'+coord+'_mm'for label in D['B']['channels'] for coord in 'xyz']+['lean_deg']+[k+'_pairs'for k in groups]+[k+'_local_mm' for k in groups]+['shoulder_sticky_L','shoulder_sticky_R','left_tip_gap_mm','right_tip_gap_mm'])
 for i,f in enumerate(T):
  for z in D:
   d=D[z]['frames'][str(f)];c=[stat([d],g,f)for g in groups.values()]
   w.writerow([f,z,*J[z][i].ravel(),round(series[z][2][i],3),*[v[1]for v in c],*[v[2]for v in c],*d['sticky'],*(d['lapgap']or['',''])])
def tidy(o):
 if isinstance(o,dict):return {k:tidy(v)for k,v in o.items()}
 if isinstance(o,list):return [tidy(r)for r in o]
 if isinstance(o,(float,np.floating)):return round(float(o),4)
 if isinstance(o,np.integer):return int(o)
 return o
(p/'measures.json').write_text(json.dumps(tidy(data),ensure_ascii=False,indent=1),'utf8')
(p/'series.json').write_text(json.dumps(series,separators=(',',':')),'utf8')
for n in data:
 tag={'wave':'wrist_ht','walk':'wrist_sep'}.get(n,'chest')
 print(n,tag,[round(v[tag],2)for v in data[n].values()])
print('master',len(T),'contact frames',[(k,*(data['master'][z]['contact'][k][0]for z in D))for k in groups])
