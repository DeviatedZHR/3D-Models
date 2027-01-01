from pathlib import Path
D=Path('D:/model/V55.6/Temp/lining')
exec(Path('V55.5/Temp/seam/run.py').read_text('utf8').split('def fields')[0].replace('V55.4/Blender','V55.5/Blender').replace('M1.blend','N1.blend').replace('o.matrix_world@p.co','p.co').replace("verts=verts@np.array(M.to_3x3()).T+np.array(M.translation)","verts=verts.astype(float)"))
def getrest():
 o=evaluate(obj('0940'));return np.array([p.vector[:] for p in o.data.attributes['U1_seamrest'].data])
def fit(vv):
 return np.round(vv*1000,1).tolist()

v,m=record(171);rest=getrest()
bands=np.array([[-.097,.067,1.216],[-.035,-.134,1.235]])
scale=np.array([[.029,.024,.037],[.024,.016,.021]])
dist=np.linalg.norm((rest[:,None,:]-bands[None,:,:])/scale[None,:,:],axis=2)
def smooth(t):
 x=np.clip(t,0.,1.);return x*x*(3.-2.*x)
w=1-smooth((dist-.71)/.85)
print('near anchors',[(i,fit(rest[i]),w[i].round(3))for i,j in matches('0940','0943') if max(w[i])>0])
for f in [171,85,184,190,194,197,200,208,215,221,236,241,248,250,253,300,382,430,445,450,452,453,455,456,460,466,476,495,500,510,515]:
 v,m=record(f);ts={k:build(k)for k in m}
 c=v['0940'];ax=c[2204]-c[73];span=np.linalg.norm(ax);ax=ax/span
 def calc(dx,dy):
  move=(w[:,0]*dx)[:,None]*[-1,.32,0]+(w[:,1]*dy)[:,None]*[0,-1,0]
  tt=build('0940',c+move*.001)
  return [len(tt.overlap(ts[n]))for n in ('0972','dress','0939','0943')]+[selftest('0940',tt)]
 rows=[calc(q,p)for q,p in [(0,0),(4,2),(8,2),(12,3),(15,4),(18,5)]]
 print(f,round(span*1e3,1),fit(ax),fit(c[54]-c[951]),' '.join('/'.join(map(str,z))for z in rows),flush=True)
