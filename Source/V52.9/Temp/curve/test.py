from pathlib import Path
import sys
here=Path(__file__).resolve().parent
d=here.parents[1];parent=d.parent/'V52.8'
sys.dont_write_bytecode=True
sys.path[:0]=[str(d/'Tools'),str(parent/'Tools')]
import validate as test,forge,links,curve529 as c,bpy,numpy as np
from mathutils.bvhtree import BVHTree
S=(parent/'Tools/section528.py').read_text(encoding='utf8')
exec('def cut('+S.split('def cut(')[1].split('def probe(')[0])
def load():
 bpy.ops.wm.open_mainfile(filepath=str(next((parent/'Blender').glob('*.blend'))),load_ui=False,use_scripts=False)
def setup(key):
 sc=next(s for s in bpy.data.scenes if s['trial']==key)
 C=bpy.context;C.window.scene=sc;sc.frame_set(1);C.view_layer.update()
 for o in sc.objects:
  if o.type!='MESH':continue
  n=test.getid(o)
  if n in ['0972','Dress','0940','0937','0943','Metal','Seat','Pin','0948','0949','0950']:
   o.data=o.data.copy()
   if n=='Metal':forge.dress(o,3,3)
 C.view_layer.update()
 return sc
def centers(m):
 z=[1360,1350,1340,1330,1323,1314,1300,1290,1280,1260];rd={}
 for n in ['0972','Dress','0940','0937','0943','Metal','Seat']:
  p,f=m[n];mid=cut(p[f]*[1e3,-1e3,1e3],0,0)
  rd[n]=np.array([(max(v)if n in ['0972','Dress']else min(v))if(v:=depths(mid,2,k))else 0 for k in z])
 return rd
def check(m,k,sc):
 c=test.contacts(m,{'Metal','Seat','Pin'})
 p=test.panels(m)
 func='def parts('+ (parent/'Tools'/'build.py').read_text(encoding='utf8').split('def parts(')[1].split('def trial(')[0]
 ctx={'BVHTree':BVHTree};exec(func,ctx)
 comp=ctx['parts'](next(o for o in sc.objects if o.type=='MESH' and test.getid(o)=='Metal'));print('metal parts',comp)
 print(k,'hits',c['hits'],'panels',{n:len(v)for n,v in p.items()},'joins',links.joints(sc),flush=True)
 for n,v in p.items():
  a,b=n.split('/')
  g=m[a][0][m[a][1][np.array(v)[:,0]]].mean(1)*[1e3,-1e3,1e3]
  print(n,g.min(0).round(2),g.max(0).round(2),g.mean(0).round(2),flush=True)
 for n,ex in c['examples'].items():print(n,ex[:2],flush=True)
if __name__=='__main__':
 args=sys.argv[sys.argv.index('--')+1:]
 for k in args:
  load()
  sc=setup(k[0]+'R2')
  base=test.meshdata(sc)
  if k[-1]=='0':
   for o in sc.objects:
    n=test.getid(o)
    if n in ['0972','Dress','0940','0937','0943','Metal','Seat','Pin','0948','0949','0950']:
     print(n,'shape tags',[(a.name,a.value,a.mute)for a in o.data.shape_keys.key_blocks]if o.data.shape_keys else [],'counts',len(o.data.vertices),len(base[n][0]),'mods',[(m.type,m.name)for m in o.modifiers])
     raw=c.xyz(o);ev=base[n][0]*[1e3,-1e3,1e3];print('error',np.max(abs(raw-ev[:len(raw)]),axis=0))
  else:print('delta',c.apply(sc,int(k[-1])))
  m=test.meshdata(sc)
  check(m,k,sc)
  print('centers delta',[(n,(p-centers(base)[n]).round(2).tolist())for n,p in centers(m).items()])
