from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from b13 import *
bpy.ops.wm.open_mainfile(filepath=str(p13),load_ui=False)
for trial in ['Z1','A1']:
 s=next(s for s in B.scenes if s.get('trial')==trial);activate(s,36);o=ids(s);co=o['0940']
 def check(f):
  s.frame_set(int(f),subframe=f%1);dg=C.evaluated_depsgraph_get()
  p,t=geom(co,dg);tr=tree(p,t)
  h=selfcheck(tr,t)
  if len(h):
   l,r=t[h[:,0]],t[h[:,1]]
   h=h[np.linalg.norm(p[l[:,:,None]]-p[r[:,None,:]],axis=3).min((1,2))>.0005]
  return p,t,h
 if trial=='Z1':
  p0,t0,h0=check(36);print('control',len(h0));continue
 for label,ob in [('none',None),('back13',co),('skin13',o['Dress'])]:
  if ob:ob.modifiers[-1 if ob==co else -2].show_viewport=False
  p,t,h=check(36)
  print(label,len(h),len(p),len(p0),np.max(abs(p0-p)) if p.shape==p0.shape else -1,flush=True)
  if len(h):
   i=np.unique(t[h]);print(i.tolist(),p[i].round(4),flush=True)
   if p.shape==p0.shape:print((p[i]-p0[i]).round(4))
   else:print('shift')
 print([(m.name,m.type)for m in o['Dress'].modifiers][-5:])

