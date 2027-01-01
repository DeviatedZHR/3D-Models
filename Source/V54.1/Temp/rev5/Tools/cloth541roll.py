"""Post-process a revised B1 lapel. Apply only after roll541 and cloth541."""
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
def apply(s,o):
 import bpy
 obj=o['0937']
 if obj.data.users>1:obj.data=obj.data.copy()
 me=obj.data
 assert me.materials[0].get('KS_V541')=='Pearl'
 a=np.load(ROOT/'Temp/clothUV_R0937.npz')
 uv=me.uv_layers['KS_Textile541']
 assert len(me.loops)==len(a['uv'])
 uv.data.foreach_set('uv',a['uv'].astype('f').ravel())
 me.update()
 mat=me.materials[0]
 if mat.users>1:mat=me.materials[0]=mat.copy()
 N=mat.node_tree.nodes
 tile=N['物理密度 · 64 根纱线'];pitch=mat['pitch_mm']
 tile.inputs['Scale'].default_value=float(a['res'])/(float(a['ppm'])*64*pitch)
 mat['reference_ppm']=float(a['ppm']);mat['chart_count']=int(a['charts'])
 mat['KS541_atlas']='R0937'
 bpy.context.view_layer.update()
 print('R0937 UV',mat['chart_count'],mat['reference_ppm'],float(pitch),len(me.loops),flush=True)
