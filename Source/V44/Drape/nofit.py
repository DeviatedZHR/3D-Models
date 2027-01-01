"""Independent no-Fit ablation only, never save the changed Blender session."""
import numpy as np
def extract(s,OB,points,cache):
 for o in OB.values():
  a=o.data.shape_keys
  if a is None:continue
  anim=a.animation_data
  if anim and anim.action:
   for layer in anim.action.layers:
    for strip in layer.strips:
     for bag in strip.channelbags:
      for fc in bag.fcurves:
       if 'key_blocks["Fit' in fc.data_path:fc.mute=True
  for k in a.key_blocks:
   if k.name.startswith('Fit'):k.value=0.
 params={}
 for f in [719,790,893,928,1057,1058,1061,1065,1192,1344]:
  s.frame_set(f)
  for n,o in OB.items():
   if o.data.shape_keys:assert not any(abs(k.value)>1e-7 for k in o.data.shape_keys.key_blocks if k.name.startswith("Fit"))
   params[f'{f}-{n}']=points(o)
 np.savez(cache/'nofit.npz',**params)
if __name__=='__main__':
 import bpy
 from pathlib import Path
 p=Path(__file__).resolve().parent;cache=p/'Scratch'
 exec((p/'collect.py').read_text('utf8').split('OB={};out={}')[0])
 OB={n:s.objects['Game_%04d'%n]for n in [844,848,849,850,938,939,940,941,942,944,946,948,951,952,953,955,956]}
 old=dict(np.load(cache/'nofit.npz'))
 extract(s,OB,points,cache)
 fresh=np.load(cache/'nofit.npz')
 print('recheck',[(k,float(np.max(np.abs(old[k]-fresh[k])))) for k in fresh.files if k.endswith('-946')])
