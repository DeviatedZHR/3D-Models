"""Restore the pre-weld sampling domain of all upper sleeve anchors.
Only replace Object Info targets on trim objects. Independent linked-data
proxies retain the pre-weld geometry order expected by the 50 / 529 modifiers.
"""
import bpy
def apply(oo):
 sc=bpy.context.scene
 if oo['0000'].get('badge536',False):return
 group=bpy.data.collections.new('V53.6 · 袖饰定位参考（隐藏）')
 sc.collection.children.link(group)
 lut={}
 for n in ['0937','0938','0939','0940']:
  src=oo[n]
  if not any(m.type=='WELD' for m in src.modifiers):continue
  o=src.copy();o.name='V53.6 · 定位参考 / '+n
  group.objects.link(o);o['surface53']=True;o['follow536']=n
  for key in ['id524','id523']:
   if key in o:del o[key]
  # Trim nodes query the ks533_prefit position that is stored just before
  # the V53.3 conformer. All subsequent modifiers can be omitted.
  keep=True
  for m in list(o.modifiers):
   if m.type=='WELD' or m.name.startswith('V53.5') or m.name.startswith('V53.6'):keep=False
   if not keep:o.modifiers.remove(m)
  o.hide_render=True;o.hide_set(True);o.hide_select=True
  lut[src]=o
 for n in ['0000','0954','0958','0974']:
  o=oo[n]
  for m in o.modifiers:
   if m.type!='NODES':continue
   for nd in m.node_group.nodes:
    if nd.type=='OBJECT_INFO' and nd.inputs[0].default_value in lut:
     nd.inputs[0].default_value=lut[nd.inputs[0].default_value]
  o['badge536']=True
 bpy.context.view_layer.update()
