from pathlib import Path
exec(Path('V55.6/Temp/lining/checkstitch.py').read_text('utf8').split('ans=[]')[0])
exec(tool('binding556'));print(binding556(s))
md=obj('0940').modifiers[-1]
def data():
 v,m=record(s.frame_current)
 ts={k:build(k) for k in m}
 return v,m,ts
def evalf(f,on):
 global v,m
 md.show_viewport=on;frame(f);v,m=record(f)
 ts={k:build(k)for k in m}
 pins={j:i for i,j in matches('0940','0943')}
 free=[]
 for a,b in ts['0943'].overlap(ts['0940']):
  A=m['0943'][a];B=m['0940'][b]
  if set(B).intersection({pins[i] for i in A if i in pins}):continue
  free.append(a)
 counts=[len(free),selftest('0940',ts['0940']),len(pins)]+[len(ts['0940'].overlap(ts[k])) for k in ('0938','0939','dress','0972')]+[len(ts['0940'].overlap(tree(k))) for k in ('0937','0953','0954','0948','0949','0950')]
 return counts,v['0943'],free
sel=[85,171,208,215,221,445,450,453,455,456,466,470,471,472,476,481,482,495,510,37,130,135,150,300,382,400,410]
rows=[]
for f in sel+[q for q in list(range(445,516))+list(range(180,266)) if q not in sel]:
 a,p0,b0=evalf(f,False);b,p1,b1=evalf(f,True)
 delta=float(1000*np.linalg.norm(p0-p1,axis=1).max())
 if f in sel or delta>0.0001 or any(x<y for x,y in zip(a,b)) or a[2]!=b[2]:print(f,a,b,delta,b1,flush=True)
 rows.append(dict(f=f,before=a,after=b,delta=delta,after_free=b1))
 Path('V55.6/Audit/lining-binding.json').write_text(json.dumps(dict(vars=['independent_hits','self','pins','0938','0939','dress','0972','0937','0953','0954','0948','0949','0950'],frames=rows),indent=1),'utf8')
