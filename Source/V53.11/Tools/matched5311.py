from pathlib import Path
import sys,numpy as np,json
R=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R.parent/'V53.5/Tools'))
import kit535 as k
U=R/'Temp';A=R/'Audit'
ref=np.load(R.parent/'V53.10/Temp/poseX.npz')
d=np.load(R.parent/'V53.4/Temp/result.npz')['src']
sel=np.flatnonzero(d>=0);ix=np.flatnonzero(ref['part']==9)[d[sel]]
ids=np.full(len(d),-1);ids[sel]=ix
faces=ref['f'];r=ref['v']
P={tag:np.load(U/(tag+'.npy'),mmap_mode='r')[:,len(k.v):len(k.v)+len(k.q)] for tag in ['Y0','Y3']}
e=k.edges(k.T);e=e[(ids[e]>=0).all(1)]
cd=lambda a:a.min(1)*1000000+a.max(1)
e=e[np.isin(cd(ids[e]),cd(k.edges(faces)))]
dist=lambda a:np.linalg.norm(a,axis=-1)
def length(v,e):return dist(v[:,e[:,0]]-v[:,e[:,1]])
q={tag:length(p,e) for tag,p in P.items()};q['X']=length(r,ids[e])
ok=np.all([a[0]>.5 for a in q.values()],axis=0)
x,y,z=P['Y0'][0,e].mean(1).T;x=np.abs(x)
rows=[]
for n,m in [('肩部',(z>1260)&(x>74)&(x<220)),('前臂',(x>270)&(x<380)),('胸廓',(z>1110)&(z<=1260)&(x<145)),('腰腹',(z>995)&(z<=1110)&(x<125)),('髋根',(z>815)&(z<=995)&(x<200)),('大腿',(z>640)&(z<=815)&(x<200)),('膝窝与膝前',(z>505)&(z<=640)),('小腿',(z>220)&(z<=505))]:
 t=m&ok
 if not np.any(t):continue
 a,b,c=[100*(a[1:,t]/a[0,t]-1)for a in q.values()]
 rows.append([n,int(t.sum()),*[round(float(np.percentile(abs(v),95)),2) for v in [a,b,c,a-c,b-c]]])
out=dict(points=len(sel),edges=int(ok.sum()),labels=['region','pairs','Y0','Y3','X','Y0-X','Y3-X'],p95_abs_percent=rows)
print(out);(A/'matched5311.json').write_text(json.dumps(out,ensure_ascii=False),'utf8')
