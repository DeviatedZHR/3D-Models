"""Flank transitions and skirt drape. Work in millimetres and keep all shape deltas."""
from core531 import *
from sleeve13 import coords
from sleeve12 import points,mesh,spin
from folds53 import update,sm,gauss
def side(p,n):
 x,y,z=p.T;u=abs(x)
 t=sm((z-1134)/30)*sm((1282-z)/41)
 g=(3.15*gauss(z-1208,48)+1.75*gauss(z-1246,32))*t
 # A small easing of the rib contour, retaining front projection, arms and beltline.
 g*=sm((u-54)/36)*sm((116-u)/12)*sm((83-abs(y+2))/40)
 return np.c_[-np.sign(x)*g,0*x,0*x]
def panel(p):
 x,y,z=p.T;u=abs(x)
 # Round the front return into the waist. Taper before the shared underarm seams.
 cap=116.0+.034*(z-1160)+.00067*(z-1181)**2
 t=sm((z-1137)/24)*sm((1244-z)/38)
 g=(.80*.5*((u-cap)+np.sqrt((u-cap)**2+9.))+1.7*sm((u-91)/26))*t
 g*=sm((u-78)/28)*sm((93-abs(y))/38)
 # The gusset runs diagonally under the front shell. Translate the return together with its outer edge.
 g+=(7.55- g)*sm((u-91)/16)*sm((122-u)/10)*sm((z-1140)/21)*sm((1201-z)/25)*sm((41-abs(y))/24)
 g*=0.883433
 dy=-0.014931*g*sm((-y-8)/21)*sm((y+77)/20)
 return np.c_[-np.sign(x)*g,dy,0*x]
def skirt(p,n):
 x,y,z=p.T;t=np.arctan2(x,5-y);a=abs(t)
 def fold(v,r): return gauss(v,r)-.43*gauss(v-r*1.25,r*.79)
 if n=='Dress':
  # The tucks fall off slightly different suspension points. Keep the lower boundary height.
  h=sm((1048-z)/241)
  dr=(z-800)*.00042
  f=(5.8*fold(t+.305-dr,.111)+3.7*fold(t+.062+.5*dr,.093)+4.9*fold(t-.215+.75*dr,.111))
  f*=h*sm((.59-a)/.22)
  f+=h*sm((a-2.35)/.55)*(3.05*gauss(3.14-a-.21,.187)-1.2*gauss(a-2.81,.127))
 elif n=='0940':
  h=sm((1050-z)/186);w=t+.17*sm((z-834)/203)
  f=3.4*fold(a-1.19-.00055*(z-839),.181)+2.35*fold(a-1.65+.00048*(z-865),.18)
  f+=4.3*fold(a-2.51-.00064*(z-843),.194)+2.85*fold(abs(w)-2.93,.145)
  f*=h*(1.-sm((-x-92)/46)*sm((z-906)/38))
 else:
  h=sm((1054-z)/224)
  f=h*sm((x-60)/44)*sm((-y-45)/48)*(2.45*fold(t-.74-.00056*(z-798),.115)+1.2*fold(t-.94,.12))
 return np.c_[f*np.sin(t),-f*np.cos(t),0*t]
def apply(sc,ob):
 report={};activate(sc,0)
 for n in ['0972','Dress','0940','Cascade','Middle','Turn']:
  o=ob[n];p=coords(o.data.vertices);d=np.zeros_like(p)
  if n in ('0972','Dress'):d+=side(p,n)
  if n!='0972':d+=skirt(p,n)
  report[n]=dict(edited=update(o,d),peak_mm=float(np.linalg.norm(d,axis=1).max()))
 activate(sc,171)
 o=ob['0940'];m=o.data;v=points(mesh(o));d=panel(v);sel=np.where(np.linalg.norm(d,axis=1)>.0001)[0]
 A=spin(rigof(sc),o)[sel]
 delta=np.einsum('nij,nj->ni',np.linalg.inv(A),d[sel])
 for nm in ['V523_RelaxFit','529 · 左臂保留垂放']:
  key=m.shape_keys.key_blocks.get(nm)
  if not key:continue
  mask=v[sel,0]>0 if nm.startswith('529') else np.ones(len(sel),bool)
  ar=np.empty_like(v,dtype='f');key.data.foreach_get('co',ar.ravel())
  ar[sel[mask]]+=delta[mask]*.001;key.data.foreach_set('co',ar.ravel())
 m.shape_keys.update_tag();m.update();o.update_tag()
 report['panel']=dict(edited=len(sel),peak_mm=float(np.linalg.norm(d,axis=1).max()))
 activate(sc,0);return report
