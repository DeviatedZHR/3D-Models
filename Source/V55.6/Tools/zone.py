from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text('utf8'));exec(tool('mesh'))
parts=('0972','Dress','0940','0941','0942')
data={}
for f in [354,571,603,648,651,652,653,654,655,660,662,665,667,670,674,678,683,687,690,701,730,734,736,738,739,740,741,742,743,744,745,746,749,751,752,753,754,755,758,759,760,761]:
 sample(f)
 vs={};ts={};trees={}
 for k in parts:
  p,t=surface(k);vs[k]=p;ts[k]=t;trees[k]=bvh(p,t);data[k+str(f)]=p.astype('f');data[k+'t']=t
 for n,m in [('Dress','0972'),('0940','0972'),('0940','Dress'),('0941','0940')]:
  pairs=trees[n].overlap(trees[m])
  if pairs:
   tri=ts[n][[k for k,j in pairs]]
   z=vs[n][tri].mean(1)
   def mm(p):return np.round(p*1000).astype(int).tolist()
   print(f,n,m,len(z),mm(z.min(0)),mm(z.max(0)),'orig',mm(data[n+'354'][tri].mean((0,1))),flush=True)
np.savez(base/('Temp/zone'+tag+'.npz'),**data)
