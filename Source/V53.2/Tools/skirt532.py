"""Lateral pattern easing, in millimetres. Preserve all source topology and the height of every hem vertex."""
from core532 import *
from sleeve13 import coords
from folds53 import update, sm
# columns: height, original white outer extent, white tuck, coat tuck
chart=np.array([
[750,221,0,0],[785,222,.6,4],[820,225,3.3,8],[842,218,7.0,13],[865,206,9.4,13],[885,195,9.7,12.8],[905,184,10.1,10.7],
[930,174,9.0,10.1],[950,168.3,9.0,11.2],[975,161.6,10.1,13.5],[990,159,11.5,15.2],[1010,155,13.2,18.0],[1025,151,13.7,19.1],[1042,144,12.8,19.3],[1055,135,10.8,16.4],[1070,123,7.6,10.1],[1085,115,5.6,6.6],[1100,109,3.8,4.1],[1115,103,2.0,2.5],[1135,97,.35,.55],[1145,95,0,0],[1300,93,0,0]],float)
def spline(z):
 a=chart[:,0];b=chart[:,1:];s=np.diff(b,axis=0)/np.diff(a)[:,None]
 t=np.zeros_like(b);t[1:-1]=np.where(s[:-1]*s[1:]>0,(s[:-1]+s[1:])*.5,0)
 i=np.searchsorted(a,z).clip(1,len(a)-1)-1
 h=(a[i+1]-a[i])[:,None];u=((z-a[i])[:,None]/h).clip(0,1)
 return (b[i]*(1-sm(u))+b[i+1]*sm(u)+u*(1-u)*h*((1-u)*t[i]-u*t[i+1])).T
def tuck(p,n):
 x,y,z=p.T;ax=np.abs(x);r,g,c=spline(z)
 # Blend into the side just above the fullest section. Leave allowance over the hip lining.
 ease=np.exp(-((z-1032)/40)**2)*sm((-x-68)/48)*sm((6-y)/18)
 g=g+1.9*ease
 c=c+2.20*ease
 # Move surfaces together through the dark cascade and the side-chain attachment.
 fac=sm((ax/r-.39)/.59)
 w=sm((ax-r+6)/31)
 if n in ('0940','0953'):w=np.maximum(w,sm((ax/r-.64)/.41))
 if n=='Dress':w=0.
 depth=1.-.5*sm((abs(y)-52)/72)
 d=(g+(c-g)*w)*fac*depth
 if n=='Dress':
  env=(ax-r+g)
  soft=(env+np.sqrt(env*env+3.0))*.47
  edge=sm((z-800)/60)*sm((y+51)/39)*(1-sm((-x-30)/80)*sm((968-z)/45))
  d=(1-edge)*d+edge*np.minimum(d,soft*sm((58-y)/31)*sm((z-780)/82))
  # Keep room where the left hip fold doubles back on a stride.
  d*=1-.18*sm((x-80)/32)*sm((y+21)/25)*sm((z-974)/49)*sm((1110-z)/40)
 if n in ('0940','0953'):d*=sm((1110-z)/32)
 d*=1.-.13*sm((x-30)/65)*sm((1060-z)/60)
 return np.c_[-np.sign(x)*d,0.*z,0.*z]
def release(o,p,d,anchor):
 # As the thigh flexes, fan the folds back out to accommodate the leg. Same schedule for the lining, chains and outer layers.
 if o.data.shape_keys is None:o.shape_key_add(name='Basis',from_mix=False)
 b=o.data.shape_keys.key_blocks[0];q=coords(b.data)
 for side,sgn in [('L',1.),('R',-1.)]:
  m=sm((35+p[:,0]*sgn)/70)
  if not (np.abs(d[:,0])*m>.001).any():continue
  k=o.shape_key_add(name='V532 · 裙片屈髋松量 '+side,from_mix=False)
  k.data.foreach_set('co',np.ascontiguousarray((q-d*m[:,None])*.001,'f').ravel())
  drv=k.driver_add("value").driver
  var=drv.variables.new();var.name='hip';var.type='TRANSFORMS'
  tgt=var.targets[0];src=anchor[side]
  tgt.id=src.id;tgt.bone_target=src.bone_target
  tgt.transform_type=src.transform_type;tgt.transform_space=src.transform_space;tgt.rotation_mode=src.rotation_mode
  drv.expression="min(1,max(0,(-hip-.39)/.75))"
 o.data.shape_keys.update_tag();o.data.update();o.update_tag()
def apply(sc,ob):
 activate(sc,0);log={}
 anchor={side:next(f.driver.variables[0].targets[0] for f in ob['Dress'].data.shape_keys.animation_data.drivers if '白裙受力 '+side in f.data_path)for side in ('L','R')}
 for n in ('Dress','0940','Cascade','Middle','Turn','0953'):
  o=ob[n];p=coords(o.data.vertices);d=tuck(p,n)
  log[n]=dict(shift_mm=round(float(abs(d).max()),4),count=update(o,d))
  release(o,p,d,anchor)
 activate(sc,0)
 return log
