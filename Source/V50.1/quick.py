from geometry import *
import tailor
def measure(f):
 v=dict(np.load(f));m,P,J,W=tailor.create()
 for name in ['raw','pose','final']:
  x=v[name];body=v[name+'972']
  line=[]
  for k in [938,939]:
   sl=sel(k);p=x[sl].astype(float);q=P[sl];ds=np.load(R/'Rig/ease50.npz')[str(k)+'_mm']
   z=pairs[owner[pairs[:,0]]==k,0]-sl.start
   e=edges(tris(k));e=e[ds[e].min(1)<=112];u=length(np.diff(p[e],axis=1)[:,0])/length(np.diff(q[e],axis=1)[:,0])
   d=gap(body,p);h=intersections(k,p,ds<=112)
   line.append([*np.round([d[z,0].min(),d[ds<=112,0].min(),u.max(),np.percentile(u,95)],2),h[-1],h[2]])
  print(f.stem,name,*line,np.round(gap(body,x[sel(946)][[264,96,2330]])[:,0],2) if 'seat' in str(f) else '')
if __name__=='__main__':
 for f in (D/sys.argv[1]).glob('*.npz'):measure(f)
