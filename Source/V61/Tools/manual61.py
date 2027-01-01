# The text block is a self-contained, manual-only Blender tool.
def manual61(response):
 src0=tool('base')
 code="""# 基石少女 W1 | 手动解算 · 在 B1 内，先另存工程副本。
# 选中一个连续动作的预览范围，按 Alt+P。使用场景帧率，首尾均包含在内。
# 只重算同区间上次自动写入的 11 条轨道。新区间要在历史动作之后。
# 改动过受保护的输出或叠入其他二次动作时会拒绝更新。不会保存文件。
HAIR, RIBBON, SKIRT, WING = 1.0, 1.0, 1.0, 1.0   # 各 0 到 1.6
FAST = True    # 原骨架适用。新增依赖变形网格的约束时改为 False
import math, hashlib, json, bpy
from mathutils import Vector, Matrix, Euler
from math import radians
s=bpy.context.scene
if s.get('trial')!='B1' or not s.use_preview_range:
 raise RuntimeError('请选择 B1 并设置连续的预览范围。')
"""
 code+=src0[src0.index('def obj('):src0.index('def avg(')]+"def update():bpy.context.view_layer.update()\n"
 code+=tool('actions')+"\n"+tool('mesh').split('def surface')[0]+"\n"
 code+=tool('flex61')+'\n'
 solve=tool('adapt61').replace("exec(tool('adapt_xpbd'))",tool('adapt_xpbd'))
 assert '    for st in track.strips:' in solve
 code+=solve.replace('    for st in track.strips:', '    if track.as_pointer() in replacing:continue\n    for st in track.strips:')+'\n'
 schema="""
def signature61(act):
 d=hashlib.sha256()
 for layer in act.layers:
  for strip in layer.strips:
   for bag in strip.channelbags:
    for fc in bag.fcurves:
     if fc.modifiers or fc.mute:raise RuntimeError('已修改曲线 '+act.name)
     d.update((fc.data_path+str(fc.array_index)).encode())
     pts=fc.keyframe_points
     data=np.empty((len(pts),2),'f')
     pts.foreach_get('co',data.ravel());d.update(data.tobytes())
     if any(p.interpolation!='LINEAR' for p in pts):raise RuntimeError('已修改插值 '+act.name)
 return d.hexdigest()
def mark61(result):
 for key in result['actions']:
  act=bpy.data.actions[key]
  act['KS61_range']=[result['start'],result['end']]
  act['KS61_check']=signature61(act)
"""
 scope=dict(bpy=bpy,np=np,hashlib=hashlib)
 exec(schema,scope);scope['mark61'](response)
 return code+schema+"""
def recalc61():
 global replacing
 lo,hi=s.frame_preview_start,s.frame_preview_end
 if lo<4900 or hi-lo<2:raise RuntimeError('需要在 4900 帧以后选取至少三帧。')
 hem=next(m.node_group for m in get('Dress').modifiers if m.name.startswith('Q1 · 步幅'))
 owners=[ks,hem]+[g for g in bpy.data.node_groups if g.name.startswith(('V60 · 丝带惯性 ','V60 · 腰羽渐弯 ','V60 · 后腰 / 饰带随形'))]
 before=set();old=[];replacing=set()
 for ob in owners:
  ad=ob.animation_data
  if ad is None:continue
  if ad.use_tweak_mode or ad.action or any(t.is_solo for t in ad.nla_tracks):
   raise RuntimeError('请先退出 NLA 编辑、活动动作或独奏模式。')
  for t in ad.nla_tracks:
   before.add(t.as_pointer())
   for st in t.strips:
    a=st.action
    if a is None or 'KS61_range' not in a or st.frame_end<lo or st.frame_start>hi:continue
    if (list(a['KS61_range'])!=[lo,hi] or len(t.strips)!=1 or st.frame_start!=lo or st.frame_end!=hi or
        st.extrapolation!='NOTHING' or t.mute or st.mute or t.lock or st.use_animated_time or
        st.use_animated_influence or st.blend_in!=0 or st.blend_out!=0 or st.scale!=1 or st.repeat!=1 or
        st.blend_type!='REPLACE' or st.modifiers or a.get('KS61_check')!=signature61(a)):
     raise RuntimeError('检测到区间重叠或已有手工修改，停止覆盖。'+t.name)
    old.append((ad,t));replacing.add(t.as_pointer())
 if len(old) not in (0,11):raise RuntimeError('原解算层不完整，请在新时间段上操作。')
 current=s.frame_current;sub=s.frame_subframe
 try:
  for ad,t in old:t.mute=True
  update()
  result=install_adapt61(lo,hi-lo+1,hair_gain=HAIR,silk_gain=RIBBON,hem_gain=SKIRT,wing_gain=WING,fast=FAST)
  if len(result['actions'])!=11:raise RuntimeError('解算条数异常')
  mark61(result)
 except BaseException:
  for ob in owners:
   ad=ob.animation_data
   if ad:
    for t in list(ad.nla_tracks):
     if t.as_pointer() not in before:ad.nla_tracks.remove(t)
  for ad,t in old:t.mute=False
  s.frame_set(current,subframe=sub);update()
  raise
 for ad,t in old:ad.nla_tracks.remove(t)
 s.frame_set(current,subframe=sub);update()
 print('已重新解算',lo,hi,result['gain'])
 return result
result61=recalc61()
"""
