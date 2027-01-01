from pathlib import Path
D=Path('D:/model/V55.6/Temp/lining')
exec(Path('V55.5/Temp/seam/run.py').read_text('utf8').split('def fields')[0].replace('V55.4/Blender','V55.5/Blender').replace('M1.blend','N1.blend').replace('o.matrix_world@p.co','p.co').replace("verts=verts@np.array(M.to_3x3()).T+np.array(M.translation)","verts=verts.astype(float)"))
def getrest():
 o=evaluate(obj('0940'));return np.array([p.vector[:] for p in o.data.attributes['U1_seamrest'].data])
def fit(vv):
 return np.round(vv*1000,1).tolist()

v,m=record(171);ref=v;rest=getrest()
print('0940 anchors',matches('0940','0943'))
for f in [85,200,208,215,445,450,453,455,456,460,466,476,495,500,510]:
 v,m=record(f);ts={k:build(k) for k in m}
 print(f,'skin dress joint L R',*[len(ts['0940'].overlap(ts[n])) for n in ['0972','dress','0943','0938','0939']],flush=True)
 for n in ['0972','dress','0943','0939']:
  a=ts['0940'].overlap(ts[n]);ix=sorted({j for k,q in a for j in m['0940'][k]})
  if not ix:continue
  vv=v['0940'][ix]
  if f in (85,208,450,453,466):
   print(n,'rest',fit(rest[ix].min(0)),fit(rest[ix].max(0)),'now',fit(vv.min(0)),fit(vv.max(0)),'n',len(ix),'index',ix[:35])
 if f==466:
  for i in sorted({j for k,q in ts['0940'].overlap(ts['dress']) for j in m['0940'][k]}):
   p=v['0940'][i];q,N,j,d=ts['dress'].find_nearest(p.tolist());print(i,fit(rest[i]),fit(p),fit(np.array(q)-p),np.round(N,2),np.round(1000*(p-np.array(q)).dot(N),2))
