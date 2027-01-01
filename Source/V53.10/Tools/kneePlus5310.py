"""Independent deep-flexion reserves for the popliteal fossa and hem."""
import numpy as np
def apply(sc,oo,src):
 for n in ['0972']:
  o=oo[n];v=o.vertex_groups
  ctl=v['V53.9 · 小刻膝周完整权重']
  arm=next(m for m in o.modifiers if m.type=='ARMATURE')
  p=np.array([r.co[:]for r in o.data.vertices])*1000.
  x,y,z=p.T
  def h(a,b,t):
   m=np.clip((t-a)/(b-a),0.,1.)
   return m*m*(3.-2.*m)
  a=h(344.,430.,z)*h(775.,675.,z)
  d=np.interp(z,[430,475,500,520,540,562,580,596,609,630,653,672,705],[.74,.74,.65,.47,.32,.19,.21,.42,.68,.81,.90,.95,1.])
  a*=1.-(1.-d)*h(3.,30.,y)
  # The pre-existing W2 reserve remains a safe deep bend target. Only
  # reduce blend weights where X1 gained posterior volume.
  a*=1.-.28*h(455.,492.,z)*h(535.,500.,z)*h(25.,48.,y)*h(89.,118.,abs(x))
  for side,sign in [('左',1),('右',-1)]:
   if not np.any(sign*x>0):continue
   g=v.new(name='5310 · '+side+'膝后深屈缓冲')
   count=0
   for i in np.flatnonzero((a>1e-6)&(sign*x>0)):
    old=ctl.weight(int(i));delta=old-a[i]
    if delta>0.00001:g.add([int(i)],float(delta),'REPLACE');count+=1
   if not count:continue
   mod=o.modifiers.new('V53.10 · '+side+'膝后深屈缓冲','VERTEX_WEIGHT_MIX')
   mod.vertex_group_a=ctl.name;mod.vertex_group_b=g.name
   mod.mix_set='AND';mod.mix_mode='SUB'
   mod.mask_constant=0.
   drv=mod.driver_add('mask_constant').driver;drv.type='SCRIPTED'
   j=drv.variables.new();j.name='bend';j.type='ROTATION_DIFF'
   for b,t in zip(['足D','ひざD'],j.targets):t.id=src;t.bone_target=side+b
   drv.expression='0.5-0.5*cos(pi*min(1.0,max(0.0,(bend-1.558)/.174)))'
   o.modifiers.move(len(o.modifiers)-1,o.modifiers.find(arm.name))
  o.update_tag()

