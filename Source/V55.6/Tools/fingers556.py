from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text('utf8'));exec(tool('mesh'))
def closest(side):
 p,t=surface('0972');source=obj('0972');m=evaluate(source).data
 mask=np.array([any(g.weight>.35 and source.vertex_groups[g.group].name.endswith('.'+side) and source.vertex_groups[g.group].name.startswith(('DEF-Wrist','DEF-Finger'))for g in v.groups)for v in m.vertices])
 t=t[mask[t].sum(1)>1];return p,t
for f in [674,678,683,688,695,701,722,731,735,738]:
 sample(f)
 p,t=surface('Dress');q,h=surface('0940');a,b=surface('0972');c=bvh(p,t)
 parts=['Dress','0940','Trim','Cascade','Middle','Turn']
 layers=[bvh(*surface(k))for k in parts]
 moving={n:surface(n)for n in ['0941','0942','0935','0936','0938','0939']}
 if f==701:
  for n in ['右腕','右ひじ','右手首','右中指１','右中指３']:
   print(n,np.round(np.array(src.pose.bones[n].head)*1000).astype(int),end=' ')
  print()
 for side in ['L','R']:
  a,b=closest(side)
  moving[side]=a,b
 def mm(k):
  v,t=moving[k];v=v[np.unique(t)]
  if k in ('0938','0939'):v=v[v[:,2]<.84]
  r=[]
  for i,g in enumerate(layers):
   if g.overlap(bvh(*moving[k])):r.append(parts[i]+':X')
   elif k in ('L','R') and i in (0,1,3):r.append(round(float(min([x[3] for p in v[::6] if (x:=g.find_nearest(p,.08))[3]!=None]+[.08]))*1000,2))
  return r if not r or any(isinstance(x,str)for x in r)else min(r)
 res={k:mm(k)for k in moving}
 print(f,{k:v for k,v in res.items() if v},flush=True)
