import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from form537 import *
from base536 import *
from hit535 import tree,selfcheck,hits
from form537 import apply as dress
R7=Path(__file__).resolve().parents[1];T7=R7/'Temp';A7=R7/'Audit'
def start():
 bpy.ops.wm.open_mainfile(filepath=str(P6),load_ui=False)
 C.preferences.filepaths.save_version=0
 sc=next(s for s in B.scenes if s.get('trial')=='U1')
 activate(sc,0)
 return sc,ids(sc)
def clone(t,n):
 activate(t,0)
 for i,o in enumerate(t.objects):o['copy537']=i
 bpy.ops.scene.new(type='FULL_COPY');sc=C.scene
 lut={ob['copy537']:ob for ob in sc.objects};rep={o:lut[o['copy537']] for o in t.objects}
 for o in sc.objects:
  for m in o.modifiers:
   if m.type=='ARMATURE' and m.object in rep:m.object=rep[m.object]
   if m.type!='NODES' or not m.node_group:continue
   group=m.node_group=m.node_group.copy()
   if group.animation_data:
    for dr in group.animation_data.drivers:
     for w0 in dr.driver.variables:
      for a in w0.targets:
       if a.id in rep:a.id=rep[a.id]
   for nd in group.nodes:
    for u in nd.inputs:
     if u.type=='OBJECT' and u.default_value in rep:u.default_value=rep[u.default_value]
 oo=ids(sc)
 for key0,o in oo.items():o.name=n+' / '+key0
 rigof(sc).name='KS · '+n
 sc['trial']=n
 sc.name=n+' / '+dict(V1='内搭贴合',V2='弧面重裁',V3='减量重裁',K1='主体迁移',K2='衣发联动')[n]
 for o in sc.objects:
  if o.get('follow536') or 'seam targets' in o.name:o.hide_set(True)
 activate(sc,0)
 return sc,oo
std=['Dress','0940','0937','0938','0939','0943','0973']
def parts(oo,dg,names):
 return {n:geom(oo[n],dg)for n in names}
def checks(obj,detail=False):
 tri={n:tree(*u) for n,u in obj.items()}
 err={};log=[]
 for n in std:
  p,t=obj[n];z=selfcheck(tri[n],t)
  if len(z):
   l,h=t[z[:,0]],t[z[:,1]];z=z[np.linalg.norm(p[l[:,:,None]]-p[h[:,None,:]],axis=3).min((1,2))>.0005]
  err[n]=len(z)
  if len(z)and detail:log.append([n,len(z),p[t[z[:3,0]]].mean(1).round(1).tolist()])
 for n,j in [('0972',a) for a in obj if a!='0972']+[('Dress','0940'),('Dress','0937'),('Dress','0973'),('0958','0940'),('0958','0937'),('0954','0939'),('0000','0938')]:
  if n not in obj or j not in obj:continue
  z=hits(tri[n],tri[j]);err[n+'_'+j]=len(z)
  if len(z)and detail:
   p,t=obj[j];cen=p[t[z[:,1]]].mean(1);log.append([n+'_'+j,len(z),cen.min(0).round(1).tolist(),cen.max(0).round(1).tolist()])
 return err,tri,log
def metrics(tri):
 res=[]
 for z in [1255,1215,1290]:
  for x in [-90,-60,30,45,60,75,90]:
   a,b,c=[tri[n].ray_cast((x,-500,z),(0,1,0))[0]for n in ['0972','Dress','0940']]
   if a and b and c and c.y<-40:
    res.append([x,z,*[round(-t.y,3)for t in (a,b,c)],round(tri['0972'].find_nearest(b)[3],3),round(tri['Dress'].find_nearest(c)[3],3)])
 return res
if __name__=='__main__':
 opts=sys.argv[sys.argv.index('--')+1:];sc,oo=start()
 n=opts[0]
 if n!='V0':dress(sc,oo,n)
 for f in ([0,37,85,120,130,140,150,160,163,171] if len(opts)==1 else list(map(int,opts[1:]))):
  activate(sc,f);dg=C.evaluated_depsgraph_get()
  e,tri,log=checks(parts(oo,dg,std+['0972','0958','0954','0000']),True)
  print(n,f,'issues',log,flush=True)
  if f in (0,171):print('gap',metrics(tri)[:7],flush=True)

