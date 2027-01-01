"""Refine posterior knee fold by bind-space transition widths."""
import numpy as np
def wcurve(p,skin):
 x,y,z=p.T
 def h(a,b,t):
  m=np.clip((t-a)/(b-a),0.,1.)
  return m*m*(3.-2.*m)
 a=h(344.,430.,z)*h(775.,675.,z)
 d=np.interp(z,[413,468,495,515,526,539,552,561,570,581,595,610,626,645,675],[.89,.92,.9,.73,.51,.32,.21,.22,.32,.54,.73,.89,.98,1,1])
 a*=1.-(1.-d)*h(10.,40.,y)
 if skin:a*=1.-.13*h(455.,492.,z)*h(535.,500.,z)*h(25.,48.,y)*h(89.,118.,abs(x))
 else:a=np.minimum(1.,a+.35*h(449.,487.,z)*h(8.,47.,y)*h(78.,106.,abs(x)))
 if skin:
  # Preserve fabric clearance around lateral sock tops. Restore the
  # central calf and retain a compact, continuous popliteal fold.
  b=np.interp(z,[413,468,496,515,525,539,551,561,570,580,589,597,607,619,635,652,675],
       [.90,.944,.948,.792,.635,.465,.310,.224,.246,.34,.425,.521,.68,.867,.992,1.,1.])
  m=h(390.,462.,z)*h(680.,645.,z)*(1.-h(76.,103.,abs(x))*h(547.,520.,z))
  a+=m*(1.-(1.-b)*h(10.+4.*h(524.,545.,z),40.+5.*h(524.,545.,z),y)-a)
  # Two soft reserves where the stocking hems converge at the outer
  # and medial calf. No change to the original bind coordinates.
  a*=1.-.045*h(450.,492.,z)*h(527.,495.,z)*h(20.,47.,y)*(h(78.,54.,abs(x))+h(100.,120.,abs(x)))
 return a
def apply(sc,oo,src):
 for n in ['0972','0959','0960','0965','0966']:
  o=oo[n];v=o.vertex_groups
  a=v['V53.9 · 小刻膝周完整权重']
  p=np.array([r.co[:] for r in o.data.vertices])*1000.
  weights=wcurve(p,n=='0972')
  for i,w in enumerate(weights):
   if w<1.e-6:continue
   a.add([i],float(w),'REPLACE')
   v['V53.9 · '+('左' if p[i,0]>0 else '右')+' · 屈膝应用区'].add([i],float(w),'REPLACE')
  o.update_tag()

