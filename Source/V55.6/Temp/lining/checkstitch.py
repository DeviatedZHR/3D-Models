from pathlib import Path
D=Path('D:/model/V55.6/Temp/lining')
exec(Path('V55.5/Temp/seam/run.py').read_text('utf8').split('def fields')[0].replace('V55.4/Blender','V55.5/Blender').replace('M1.blend','N1.blend').replace('o.matrix_world@p.co','p.co').replace("verts=verts@np.array(M.to_3x3()).T+np.array(M.translation)","verts=verts.astype(float)"))
def getrest():
 o=evaluate(obj('0940'));return np.array([p.vector[:] for p in o.data.attributes['U1_seamrest'].data])
def fit(vv):
 return np.round(vv*1000,1).tolist()

def tool(k):return Path('V55.6/Tools/'+k+'.py').read_text('utf8')
exec(tool('ease'));print('install',install556(s))
exec(tool('lining556'));print('lining',lining556(s))
ans=[]
def info(t,pins):
 d={}
 for n in ('0940','0938','0939'):
  pairs=t['0943'].overlap(t[n])
  toStrip={i:j for i,j in pins[n]}
  weld=[];free=[]
  for a,b in pairs:
   A=m['0943'][a];B=m[n][b]
   if set(A).intersection({toStrip[i] for i in B if i in toStrip}):weld.append((a,b))
   else:free.append((a,b))
  d[n]=[len(weld),len(free),len(toStrip)]
  if n=='0940' and free:
   ix=sorted({k for a,b in free for k in m['0940'][b]})
   print('free points:',f,ix,flush=True)
 return d
for f in [0,37,83,85,87,171,194,200,208,215,221,248,300,382,413,445,450,453,455,456,466,470,471,472,476,481,482,495,510]:
 v,m=record(f);ts={k:build(k)for k in ('0940','0938','0939','0943')}
 pins={k:matches(k,'0943')for k in ('0940','0938','0939')}
 row=info(ts,pins);ans.append([f,row]);print(f,row,flush=True)
Path('V55.6/Audit/lining-stitches.json').write_text(json.dumps(dict(variables=['shared_anchor_hits','not_shared','anchors'],rows=ans),indent=1),'utf8')
