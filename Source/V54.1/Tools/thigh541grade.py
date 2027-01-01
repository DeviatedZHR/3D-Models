from thigh541surface import *
ims=[];rows={}
for key in ['before','after']:
 a,n,i,xyz=project(key,cam())
 ims.append(a)
 r=np.cumsum((i>=0).ravel()).reshape(i.shape)
 s=[]
 for x0,x1 in [(232,267),(331,380)]:
  for window in [8,14]:
   Y,X=np.mgrid[275:305,x0:x1]
   q=(i[Y,X]>=0)&(i[Y-window,X]>=0)&(i[Y+window,X]>=0)
   Y,X=Y[q],X[q]
   d=np.degrees(np.arccos(np.clip((norm(n[Y-window,X]+n[Y+window,X])*n[Y,X]).sum(-1),-1,1)))
   print(key,x0,window,len(d),np.percentile(d,[50,90,95,100]))
   s.append(dict(x0=x0,x1=x1,y0=275,y1=305,step=window,count=len(d),err=np.percentile(d,[50,90,95,100]).round(5).tolist()))
 rows[key]=s
a=np.hstack([t[245:367,217:421]for t in ims]);Image.fromarray(a).resize((1632,488),Image.Resampling.LANCZOS).save(T/'thigh541probe.png')
(T/'thigh541stats.json').write_text(json.dumps(rows,indent=1))
