import sys,hashlib,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from base536 import *
from hit535 import hits,tree,selfcheck
def check():
 bpy.ops.wm.open_mainfile(filepath=str(P6),load_ui=False)
 pre=hashlib.sha256(P6.read_bytes()).hexdigest()
 names='Dress 0940 0937 0938 0939'.split();gar=names+' 0943 0959 0960 0961 0963 0973'.split()
 t0=time.time()
 for label in ['U1','T1']:
  if label=='T1' and 'quick' in sys.argv:continue
  sc=next(a for a in B.scenes if a.get('trial')==label);activate(sc,0);oo=ids(sc)
  arm=rigof(sc);assert len(arm.data.bones)==156
  skin=oo['0972'].copy()
  for m in list(skin.modifiers):
   if m.type=='MASK':skin.modifiers.remove(m)
  sc.collection.objects.link(skin)
  if label=='U1':
   q=k.v[k.lab=='0943'];refs={};extra=[]
   for n in ['0937','0938','0939','0940']:
    p=k.v[k.lab==n];D=k.lens(q[:,None]-p[None]);ii,jj=np.where(D<.02)
    ix=np.where((D.min(1)<2.6)&(np.arange(len(q))>=199)&(np.arange(len(q))%2==1))[0]
    if n=='0937':ii=np.r_[ii,ix];jj=np.r_[jj,D[ix].argmin(1)]
    refs[n]=ii,jj
   w=np.lib.format.open_memmap(U6/'film.npy',mode='w+',dtype='f',shape=old.shape)
  rows=[];areas=[];hidx=k.select(k.head);clips=[];S=np.load(k.U/'shorts.npz');E=k.edges(S['f']);skipped=['0972','0973']
  mp={n:np.flatnonzero(k.lab==n)for n in k.ids}
  for f in range(172):
   activate(sc,f);dg=C.evaluated_depsgraph_get();d={};a={};sf={};g={}
   for n in gar+['0972']:
    o=oo[n];p,t=geom(o,dg);a[n]=p;sf[n]=t;g[n]=tree(p,t)
    if n in names+['0973']:
     z=selfcheck(g[n],t)
     d[n+'_raw']=len(z)
     if len(z):
      l,h=t[z[:,0]],t[z[:,1]];z=z[np.linalg.norm(p[l[:,:,None]]-p[h[:,None,:]],axis=3).min((1,2))>.0005]
     d[n]=len(z)
     if n in ['0937','0938','0939','0940'] and len(z) and label=='U1':
      areas.append([n,f,t[z[:,0]].tolist(),t[z[:,1]].tolist()])
    if n in names and label=='U1' and len(p)!=len(o.data.vertices):a[n]=indexed(o,dg)[0]
   for n,j in [('0972',i)for i in gar]+[('Dress','0940'),('Dress','0973')]:
    h=hits(g[n],g[j]);d[n+'_'+j]=len(h)
    if len(h):
     p0,t0a=geom(oo[j],dg);cen=p0[t0a[h[:,1]]].mean(1);clips.append([f,n+'_'+j,len(h),cen.min(0).round(1).tolist(),cen.max(0).round(1).tolist()])
   p,t=geom(skin,dg);d['skin_self']=len(selfcheck(tree(p,t),t))
   if label=='U1':
    u={}
    for n,(ii,jj) in refs.items():u['joint_'+n]=float(k.lens(a['0943'][ii]-a[n][jj]).max())
    u['joint_self']=len(selfcheck(g['0943'],sf['0943']))
    for n,others in [('0000',['0938']),('0954',['0939']),('0958',['0937','0939','0940'])]:
     ph,fh=geom(oo[n],dg);gh=tree(ph,fh)
     for z in others:u['hardware_'+n+'_'+z]=len(hits(gh,g[z]))
    extra.append(u)
    v=np.vstack([k.v[mp[n]] if n in skipped else (a[n] if n in a else coords(oo[n],dg)) for n in k.ids]);w[f]=np.vstack([v,p,a['0973']])
    d['head']=float(k.lens(v[hidx]-old[f,:pc][hidx]).max())
   else:
    d['ref']=max(float(k.lens(a[n]-old[f,mp[n]]).max())for n in names)
    d['skinref']=float(k.lens(p-old[f,pc:scut]).max())
   L=k.lens(np.diff(a['0973'][E],axis=1)[:,0])
   if f==0:L0=L
   d['shortmax']=float((L/L0).max());d['shortmin']=float((L/L0).min());d['p99']=float(np.percentile(L/L0,99))
   rows.append(d)
   if f%30==0:print(label,f,round(time.time()-t0,1),len(clips),flush=True)
  report={n:[sum(x[n]>0 for x in rows),sum(x[n] for x in rows),max(x[n] for x in rows),int(np.argmax([x[n] for x in rows]))]for n in d}
  print('status',label,{n:v for n,v in report.items() if v[1] and not n.endswith('_raw')},flush=True)
  if label=='U1':
   w.flush();xz={n:[float(max(row[n] for row in extra)),int(np.argmax([row[n] for row in extra]))] for n in extra[0]}
   print('assembly',xz,flush=True);dump6('joints536.json',dict(count=sum(len(p[0]) for p in refs.values()),peaks=xz,frames=extra))
  dump6(label+'.json',dict(sha256=pre,version=bpy.app.version_string,frames=rows,stats=report,clips=clips,areas=areas))
 assert pre==hashlib.sha256(P6.read_bytes()).hexdigest()
if __name__=='__main__':check()
