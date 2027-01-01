"""B1 表情试播。运行一次挂接，一次卸下。不会替换其它动作，也不写盘。"""
import bpy
def toggle_l1():
 scene=bpy.context.scene
 if scene.get('trial')!='B1':raise RuntimeError('请先切换到 B1 场景')
 act=bpy.data.actions['L1 · 回眸浅笑']
 clip=act.layers[0].strips[0]
 parts=[]
 for slot in act.slots:
  obj=next(o for o in scene.objects if o.name.partition('.')[0]=='K2 / '+slot.name_display)
  q=obj.data.shape_keys
  anim=q.animation_data_create()
  keys=[q.path_resolve(fc.data_path[:-6]) for fc in clip.channelbag(slot).fcurves]
  parts.append((anim,slot,keys))
 if all(anim.action==act and anim.action_slot==slot for anim,slot,_ in parts):
  for anim,slot,keys in parts:
   anim.action=None
   for k in keys:k.value=0.
 elif all(anim.action is None and not anim.nla_tracks and not anim.drivers and all(abs(k.value)<1.e-6 for k in ks) for anim,_,ks in parts):
  for anim,slot,_ in parts:
   anim.action=act;anim.action_slot=slot
  scene.frame_set(0)
 else:raise RuntimeError('已有表情、驱动器或动画占用，未替换。可在全新工作副本试播。')
 scene.frame_set(scene.frame_current);bpy.context.view_layer.update()
toggle_l1()
