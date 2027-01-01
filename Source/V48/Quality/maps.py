from depth import *
def conv(a):
 return np.where(np.isfinite(a),np.rint(a*100),-2147483648).astype('<i4')
def render(d,versions):
 tag=str(versions[-1])
 effects=json.loads((d/f'effects{tag}.json').read_bytes())
 data={}
 with (d/f'direct{tag}.csv').open(encoding='utf-8-sig')as f:
  a=np.array(list(csv.reader(f))[1:],float)
 def scores(x):
  v=x.sum(0)
  return [v[6]/v[5]*100,v[12]/v[14]*100,v[13]/v[14]*100,int(v[5]),int(v[14])]
 total={v:[scores(a[(a[:,4]==v)&((a[:,1]==j)|(j==8))])for j in range(9)]for v in versions}
 for f in KEYS:
  fields=dict(np.load(d/f'seat-{tag}-F{f:03d}.npz'))
  for j in range(8):
   raw=data[f'{f}_{j}']={}
   indices=[]
   for v in versions:
    k=f'v{v}_a{j}_'
    idx=fields[k+'index'];indices.append(idx)
    b=np.empty(len(idx),dtype=[('index','<u4'),('id','<u2'),('next','<u2'),('gap','<i4'),('old','<i4'),('mask','u1')])
    b['index']=idx;b['id']=fields[k+'first'];b['next']=fields[k+'second']
    b['gap']=conv(fields[k+'zDiff']);b['old']=conv(fields[k+'fixed'])
    b['mask']=fields[k+'target'].astype('u1')+fields[k+'old'].astype('u1')*2
    assert b.dtype.itemsize==17
    raw[v]=base64.b64encode(zlib.compress(b.tobytes(),4)).decode()
    raw['stat'+str(v)]=scores(a[(a[:,0]==f)&(a[:,1]==j)&(a[:,4]==v)])
   idx=np.concatenate(indices);x=idx%W;y=idx//W
   size=max(float(x.max()-x.min()+16),float((y.max()-y.min()+16)*1.84))
   raw['box']=[int((x.max()+x.min()-size)/2),int((y.max()+y.min()-size/1.84)/2),int(size),int(size/1.84)]
 html=(P/'map.html.in').read_text('utf8')
 info=dict(data=data,keys=KEYS,versions=versions,angles=angles,effects=effects,totals=total)
 target=(Q/'Scratch/Quality/oldMap.html') if versions[-1]==47 else (P/'首个对象与深度差.html')
 target.write_text(html.replace('__DATA__',json.dumps(info,ensure_ascii=False,separators=(',',':'))),'utf8')
 print('ID maps',target.stat().st_size,flush=True)
if __name__=='__main__':render(P/'Depth',[46,47]if 'old'in sys.argv else [46,47,48])

