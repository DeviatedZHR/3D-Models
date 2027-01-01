from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text('utf8'));exec(tool('mesh'))
if mode=='base':
 exec(tool('ease'));install556(s)
 if detail==2:exec(tool('lining556'));print(lining556(s))
parts=['0938','0939','0940','0943','0972','Dress','0937']
def test(f):
 sample(f)
 v,t={},{};trees={}
 for k in parts:
  v[k],t[k]=surface(k);trees[k]=bvh(v[k],t[k])
 def pair(i,j):
  return len(trees[i].overlap(trees[j]))
 def self(k):
  return sum(1 for i,j in trees[k].overlap(trees[k]) if i<j and not set(t[k][i]).intersection(t[k][j]))
 def seam(k):
  return sum(nearest(v['0943'],trees[k])<.000001)
 return dict(f=f,arm=[pair(k,'0940') for k in parts[:2]],body=[pair(k,'0972')for k in parts[:3]],lining=pair('0940','Dress'),self=[self(k)for k in parts[:4]],anchor=[int(seam(k))for k in parts[:3]],tab=[pair(k,'0943') for k in parts[:3]],collar=[pair(k,'0937') for k in parts[:2]])
frames=[int(a)for a in args[3:]] if len(args)>3 else [0,5,12,25,37,50,70,85,130,145,160,171,190,194,195,199,208,216,232,300,386,410]+list(range(440,518,2))
out=[]
for f in frames:
 a=test(f);out.append(a);print(f,*[str(q)for q in list(a.values())[1:]],flush=True)
(base/'Audit'/('probe-'+tag+'.json')).write_text(json.dumps(out,indent=1),'utf8')
