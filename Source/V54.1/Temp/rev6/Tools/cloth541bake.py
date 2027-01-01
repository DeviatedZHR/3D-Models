"""Migrate additional loops only. Source 2D placement by yoke541place.py, actual-triangle SAT checked."""
from pathlib import Path
import numpy as np
def apply(s,o):
 import bpy
 me=o['Dress'].data
 assert len(me.loops)==19756*3 and me.users==1
 with np.load(Path(__file__).with_suffix('.npz')) as ext:
  for key in ['KS_Bake16','KS_Textile54']:
   arr=np.empty((len(me.loops),2),'f')
   me.uv_layers[key].data.foreach_get('uv',arr.ravel())
   arr[18593*3:]=ext[key]
   me.uv_layers[key].data.foreach_set('uv',arr.ravel())
 me.update();o['Dress'].update_tag();bpy.context.view_layer.update()
