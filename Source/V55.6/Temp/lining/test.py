from pathlib import Path
D=Path('D:/model/V55.6/Temp/lining')
exec(Path('V55.5/Temp/seam/run.py').read_text('utf8').split('def fields')[0].replace('V55.4/Blender','V55.5/Blender').replace('M1.blend','N1.blend').replace('o.matrix_world@p.co','p.co').replace("verts=verts@np.array(M.to_3x3()).T+np.array(M.translation)","verts=verts.astype(float)"))
def getrest():
 o=evaluate(obj('0940'));return np.array([p.vector[:] for p in o.data.attributes['U1_seamrest'].data])
def fit(vv):
 return np.round(vv*1000,1).tolist()

def tool(k):return Path('V55.6/Tools/'+k+'.py').read_text('utf8')
exec(tool('ease')); print('install',install556(s))
exec(tool('lining556')); print('lining',lining556(s))
mod=obj('0940').modifiers[-1]
def metric(f):
 global v,m
 v,m=record(f);ts={k:build(k)for k in m}
 t=ts['0940'];w=v['0940'];a=[len(t.overlap(ts[k]))for k in ('0972','dress','0938','0939','0943')]+[selftest('0940',t),len(matches('0940','0943'))]
 detail={k:sorted({i for j,h in t.overlap(ts[k]) for i in m['0940'][j]}) for k in ('0972','dress')}
 return a,w,detail
out=[]
sel=[85,171,208,215,221,445,450,453,455,456,466,470,471,472,476,481,482,495,510]
for f in sel+[j for j in list(range(445,516))+list(range(180,266))+[0,37,75,83,87,107,120,135,165,270,300,350,382,391,410,430,525] if j not in sel]:
 mod.show_viewport=False;r0,w0,d0=metric(f)
 mod.show_viewport=True;r1,w1,d1=metric(f)
 delta=float(np.linalg.norm(w1-w0,axis=1).max()*1e3)
 if f in sel or any(a>b for a,b in zip(r1[:6],r0[:6])) or r1[6]<r0[6] or any(r1[:2]):
  print(f,r0,r1,round(delta,2),str(d1)[:182],flush=True)
 out.append(dict(frame=f,before=r0,after=r1,mm=delta,detail=d1))
 Path('V55.6/Audit/lining-regression.json').write_text(json.dumps(dict(variables=['0940/0972','0940/Dress','0940/0938','0940/0939','0940/0943','0940self','0940-0943 pins'],frames=out),indent=1),'utf8')
