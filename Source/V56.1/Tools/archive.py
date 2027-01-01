from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text('utf8'));exec(tool('mesh'))
def test(n):
 o=evaluate(get(n))
 v,_=surface(n);m=np.array(carrier.matrix_world.inverted()@o.matrix_world)
 return v@m[:3,:3].T+m[:3,3]
if detail&1:
 exec(tool('charm'));install_charm(s);update()
ts={k:surface(k)[1]for k in ['0942','0953']}
for k in ts:print(k,get(k).name,[m.name for m in get(k).modifiers],[m.name for m in get(k).data.materials],coords(test(k).min(0)),coords(test(k).max(0)))
def probe(f):
 sample(f);v,w=map(test,ts)
 h=bvh(v,ts['0942']).overlap(bvh(w,ts['0953']))
 if h:
  i,j=np.array(h).T
  print(f,len(h),coords(v[ts['0942'][i]].mean((0,1))),np.unique(ts['0953'][j]).tolist()[:12])
 else:print(f,len(h))
for f in [264,270,276,390,414,540,546,863]:probe(f)
for k in ts:
 for m in get(k).modifiers:
  if m.name.startswith(('Q1 · 步幅','R1 ·')):
   m.show_viewport=False;update();print(k,m.name)
   probe(414);m.show_viewport=True;update()
